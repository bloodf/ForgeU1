#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <limits.h>
#include <unistd.h>
#include <errno.h>
#include <fcntl.h>
#include <ctype.h>
#include <stdint.h>

#include <sys/stat.h>
#include <sys/types.h>

#include "rkcrc.h"
#include "rkafp.h"

#define UPDATE_MAGIC	"RKAF"
#define ARRAY_LEN(a)	(sizeof(a) / sizeof((a)[0]))

unsigned int filestream_crc(FILE *fs, size_t stream_len)
{
	char buffer[1024];
	unsigned int crc = 0;

	while (stream_len)
	{
		int read_len = stream_len < sizeof(buffer) ? stream_len : sizeof(buffer);
		read_len = fread(buffer, 1, read_len, fs);
		if (!read_len)
			break;

		RKCRC(crc, buffer, read_len);
		stream_len -= read_len;
	}

	return crc;
}

//////////////////////////////////////////////////////////////////////////////////////////////////////////////////
// unpack functions

int create_dir(char *dir) {
	char *sep = dir + (*dir == '/');
	while ((sep = strchr(sep, '/')) != NULL) {
		*sep = '\0';
		if (mkdir(dir, 0755) != 0 && errno != EEXIST) {
			printf("Can't create directory: %s\n", dir);
			return -1;
		}

		*sep = '/';
		sep++;
	}

	return 0;
}

int extract_file(FILE *fp, off_t ofst, size_t len, const char *path) {
	FILE *ofp;
	char buffer[1024];

	if ((ofp = fopen(path, "wb")) == NULL) {
		printf("Can't open/create file: %s\n", path);
		return -1;
	}

	if (fseeko(fp, ofst, SEEK_SET) != 0) {
		printf("Can't seek to file data: %s\n", path);
		fclose(ofp);
		return -1;
	}
	while (len)
	{
		size_t read_len = len < sizeof(buffer) ? len : sizeof(buffer);
		read_len = fread(buffer, 1, read_len, fp);
		if (!read_len)
			break;
		if (fwrite(buffer, 1, read_len, ofp) != read_len)
			break;
		len -= read_len;
	}
	if (fclose(ofp) != 0 || len) {
		printf("Can't extract file: %s\n", path);
		return -1;
	}

	return 0;
}

// The path must stay inside the output directory
static int is_safe_filename(const char *name) {
	const char *p = name;

	if (!*name || *name == '/')
		return 0;

	while (p) {
		if (strncmp(p, "..", 2) == 0 && (p[2] == '/' || p[2] == '\0'))
			return 0;
		p = strchr(p, '/');
		if (p)
			p++;
	}

	return 1;
}

int unpack_update(const char* srcfile, const char* dstdir) {
	FILE *fp = NULL;
	struct update_header header;
	unsigned int crc = 0;
	int ret = 0;

	fp = fopen(srcfile, "rb");
	if (!fp) {
		fprintf(stderr, "can't open file \"%s\": %s\n", srcfile,
				strerror(errno));
		goto unpack_fail;
	}

	fseek(fp, 0, SEEK_SET);
	if (sizeof(header) != fread(&header, 1, sizeof(header), fp)) {
		fprintf(stderr, "Can't read image header\n");
		goto unpack_fail;
	}

	if (strncmp(header.magic, RKAFP_MAGIC, sizeof(header.magic)) != 0) {
		fprintf(stderr, "Invalid header magic\n");
		goto unpack_fail;
	}

	fseek(fp, header.length, SEEK_SET);
	if (sizeof(crc) != fread(&crc, 1, sizeof(crc), fp))
	{
		fprintf(stderr, "Can't read crc checksum\n");
		goto unpack_fail;
	}

	
	printf("Check file...");
	fflush(stdout);
	fseek(fp, 0, SEEK_SET);
	if (crc != filestream_crc(fp, header.length)) {
		printf("Fail\n");
		goto unpack_fail;
	}
	printf("OK\n");

	if (header.num_parts > ARRAY_LEN(header.parts)) {
		fprintf(stderr, "Too many parts: %u\n", header.num_parts);
		goto unpack_fail;
	}

	printf("------- UNPACK -------\n");
	if (header.num_parts) {
		unsigned i;
		char dir[PATH_MAX];

		for (i = 0; i < header.num_parts; i++) {
			struct update_part *part = &header.parts[i];
			part->name[sizeof(part->name) - 1] = '\0';
			part->filename[sizeof(part->filename) - 1] = '\0';
			printf("Unpacking: name=%s filename=%s\tnand_addr=%u/%u\tpos=%u/%u/%u\n",
				part->name, part->filename,
				part->nand_addr, part->nand_size,
				part->pos, part->size, part->padded_size);

			if (strcmp(part->filename, "SELF") == 0) {
				printf("Skip SELF file.\n");
				continue;
			}

			if (!is_safe_filename(part->filename)) {
				fprintf(stderr, "Invalid filename: %s\n", part->filename);
				ret = -1;
				continue;
			}

			if ((uint64_t)part->pos + part->size > header.length) {
				fprintf(stderr, "Invalid part: %s\n", part->name);
				ret = -1;
				continue;
			}

			// parameter 多出文件头8个字节,文件尾4个字节
			if (memcmp(part->name, "parameter", 9) == 0) {
				if (part->size < 12) {
					fprintf(stderr, "Invalid part: %s\n", part->name);
					ret = -1;
					continue;
				}
				part->pos += 8;
				part->size -= 12;
			}

			snprintf(dir, sizeof(dir), "%s/%s", dstdir, part->filename);

			if (create_dir(dir) != 0 ||
				extract_file(fp, part->pos, part->size, dir) != 0)
				ret = -1;
		}
	}

	fclose(fp);

	return ret;

unpack_fail:
	if (fp) {
		fclose(fp);
	}

	return -1;
}

////////////////////////////////////////////////////////////////////////////////////////////////////////////
// pack functions

struct pack_part {
	char name[32];
	char filename[60];
	unsigned int nand_addr;
	unsigned int nand_size;
};

struct partition {
	char name[32];
	unsigned int start;
	unsigned int size;
};

typedef struct {
	unsigned int version;

	char machine_model[0x22];
	char machine_id[0x1e];
	char manufacturer[0x38];

	unsigned int num_package;
	struct pack_part packages[16];

	unsigned int num_partition;
	struct partition partitions[16];
} PackImage;

static PackImage package_image;

int parse_partitions(char *str) {
	char *parts;
	char *part, *token1 = NULL, *ptr;
	struct partition *p_part;
	unsigned int i;

	parts = strchr(str, ':');

	if (parts) {
		*parts = '\0';
		parts++;
		part = strtok_r(parts, ",", &token1);

		for (; part; part = strtok_r(NULL, ",", &token1)) {
			if (package_image.num_partition >= ARRAY_LEN(package_image.partitions)) {
				printf("Too many partitions\n");
				return -1;
			}
			p_part = &(package_image.partitions[package_image.num_partition]);

			p_part->size = strtol(part, &ptr, 16);
			ptr = strchr(ptr, '@');
			if (*part == '-' && ptr == part+1) {
				// size = "-" means use whole remaining space
				p_part->size = (unsigned int)-1;
			}
			if (!ptr)
				continue;

			ptr++;
			p_part->start = strtol(ptr, &ptr, 16);

			for (; *ptr && *ptr != '('; ptr++);

			for (i = 0, ptr++; i < sizeof(p_part->name) && *ptr && *ptr != ')'; i++, ptr++)
			{
				p_part->name[i] = *ptr;
			}

			if (i < sizeof(p_part->name))
				p_part->name[i] = '\0';
			else
				p_part->name[i-1] = '\0';

			// since parameter.txt uses `userdata:grow` but we want just `userdata`
			char *drop_grow = strstr(p_part->name, ":grow");
			if (drop_grow) {
				*drop_grow = '\0';
			}

			package_image.num_partition++;
		}

		for (i = 0; i < package_image.num_partition; ++i)
		{
			p_part = &(package_image.partitions[i]);
		}
	}

	return 0;
}

int action_parse_key(char *key, char *value) {
	if (strcmp(key, "FIRMWARE_VER") == 0) {
		unsigned int a = 0, b = 0, c = 0;
		sscanf(value, "%d.%d.%d", &a, &b, &c);
		package_image.version = (a << 24) + (b << 16) + c;
	} else if (strcmp(key, "MACHINE_MODEL") == 0) {
		package_image.machine_model[sizeof(package_image.machine_model) - 1] =
				0;
		strncpy(package_image.machine_model, value,
				sizeof(package_image.machine_model));
		if (package_image.machine_model[sizeof(package_image.machine_model) - 1])
			return -1;
	} else if (strcmp(key, "MACHINE_ID") == 0) {
		package_image.machine_id[sizeof(package_image.machine_id) - 1] = 0;
		strncpy(package_image.machine_id, value,
				sizeof(package_image.machine_id));
		if (package_image.machine_id[sizeof(package_image.machine_id) - 1])
			return -1;
	} else if (strcmp(key, "MANUFACTURER") == 0) {
		package_image.manufacturer[sizeof(package_image.manufacturer) - 1] = 0;
		strncpy(package_image.manufacturer, value,
				sizeof(package_image.manufacturer));
		if (package_image.manufacturer[sizeof(package_image.manufacturer) - 1])
			return -1;
	} else if (strcmp(key, "CMDLINE") == 0) {
		char *param, *token1 = NULL;
		char *param_key, *param_value;
		param = strtok_r(value, " ", &token1);

		while (param) {
			param_key = param;
			param_value = strchr(param, '=');

			if (param_value)
			{
				*param_value = '\0';
				param_value++;

				if (strcmp(param_key, "mtdparts") == 0 &&
					parse_partitions(param_value) != 0)
					return -1;
			}

			param = strtok_r(NULL, " ", &token1);
		}
	}
	return 0;
}

int parse_parameter(const char *fname) {
	char line[512], *startp, *endp;
	char *key, *value;
	FILE *fp;

	if ((fp = fopen(fname, "r")) == NULL) {
		printf("Can't open file: %s\n", fname);
		return -1;
	}

	while (fgets(line, sizeof(line), fp) != NULL) {
		startp = line;
		endp = line + strlen(line) - 1;
		if (*endp != '\n' && *endp != '\r' && !feof(fp))
			break;

		// trim line
		while (isspace(*startp))
			++startp;

		while (isspace(*endp))
			--endp;
		endp[1] = 0;

		if (*startp == '#' || *startp == 0)
			continue;

		key = startp;
		value = strchr(startp, ':');

		if (!value)
			continue;

		*value = '\0';
		value++;

		if (action_parse_key(key, value) != 0) {
			printf("Invalid parameter: %s\n", key);
			fclose(fp);
			return -1;
		}
	}

	if (!feof(fp)) {
		printf("File read failed!\n");
		fclose(fp);
		return -3;
	}

	fclose(fp);

	return 0;
}

static struct partition first_partition =
{
		"parameter",
		0,
		// fixed size 16KB
		0x4000
};

struct partition* find_partition_byname(const char *name)
{
	int i;
	struct partition *p_part;

	for (i = package_image.num_partition - 1; i >= 0; i--)
	{
		p_part = &package_image.partitions[i];
		if (strcmp(p_part->name, name) == 0)
			return p_part;
	}

	if (strcmp(name, first_partition.name) == 0)
	{
		return &first_partition;
	}

	return NULL;
}

struct pack_part* find_package_byname(const char *name)
{
	int i;
	struct pack_part *p_pack;

	for (i = package_image.num_partition - 1; i >= 0; i--)
	{
		p_pack = &package_image.packages[i];
		if (strcmp(p_pack->name, name) == 0)
			return p_pack;
	}

	return NULL;
}

int append_package(const char *name, const char *path)
{
	struct partition *p_part;
	struct pack_part *p_pack;

	if (package_image.num_package >= ARRAY_LEN(package_image.packages)) {
		printf("Too many packages\n");
		return -1;
	}
	p_pack = &package_image.packages[package_image.num_package];

	if (strlen(name) >= sizeof(p_pack->name) || strlen(path) >= sizeof(p_pack->filename)) {
		printf("Package name or path is too long: %s %s\n", name, path);
		return -1;
	}
	strcpy(p_pack->name, name);
	strcpy(p_pack->filename, path);

	p_part = find_partition_byname(name);
	if (p_part)
	{
		p_pack->nand_addr = p_part->start;
		p_pack->nand_size = p_part->size;
	} else {
		p_pack->nand_addr = (unsigned int)-1;
		p_pack->nand_size = 0;
	}

	package_image.num_package++;
	return 0;
}

int get_packages(const char *fname)
{
	char line[512], *startp, *endp;
	char *name, *path;
	FILE *fp;

	if ((fp = fopen(fname, "r")) == NULL) {
		printf("Can't open file: %s\n", fname);
		return -1;
	}

	while (fgets(line, sizeof(line), fp) != NULL) {
		startp = line;
		endp = line + strlen(line) - 1;
		if (*endp != '\n' && *endp != '\r' && !feof(fp))
			break;

		// trim line
		while (isspace(*startp))
			++startp;

		while (isspace(*endp))
			--endp;
		endp[1] = 0;

		if (*startp == '#' || *startp == 0)
			continue;

		name = startp;

		while (*startp && *startp != ' ' && *startp != '\t')
			startp++;

		while (*startp == ' ' || *startp == '\t')
		{
			*startp = '\0';
			startp++;
		}

		path = startp;

		if (append_package(name, path) != 0) {
			fclose(fp);
			return -1;
		}
	}

	if (!feof(fp)) {
		printf("File read failed!\n");
		fclose(fp);
		return -3;
	}

	fclose(fp);

	return 0;
}

int import_package(FILE *ofp, struct update_part *pack, const char *path)
{
	FILE *ifp;
	char buf[2048];
	size_t readlen;

	pack->pos = ftell(ofp);
	ifp = fopen(path, "rb");
	if (!ifp)
		return -1;

	if (strcmp(pack->name, "parameter") == 0)
	{
		unsigned int crc = 0;
		struct param_header *header = (struct param_header*)buf;
		memcpy(header->magic, "PARM", sizeof(header->magic));

		readlen = fread(buf + sizeof(*header), 1, sizeof(buf) - 12, ifp);
		header->length = readlen;
		RKCRC(crc, buf + sizeof(*header), readlen);
		readlen += sizeof(*header);
		memcpy(buf + readlen, &crc, sizeof(crc));
		readlen += sizeof(crc);
		memset(buf+readlen, 0, sizeof(buf) - readlen);

		if (ferror(ifp) || fwrite(buf, 1, sizeof(buf), ofp) != sizeof(buf))
			goto import_failed;
		pack->size += readlen;
		pack->padded_size += sizeof(buf);
	} else {
		do {
			readlen = fread(buf, 1, sizeof(buf), ifp);
			if (ferror(ifp))
				goto import_failed;
			if (readlen == 0)
				break;

			if (readlen < sizeof(buf))
				memset(buf + readlen, 0, sizeof(buf) - readlen);

			if (fwrite(buf, 1, sizeof(buf), ofp) != sizeof(buf))
				goto import_failed;
			pack->size += readlen;
			pack->padded_size += sizeof(buf);
		} while (!feof(ifp));
	}

	fclose(ifp);

	return 0;

import_failed:
	fclose(ifp);
	return -1;
}

int append_crc(FILE *fp)
{
	unsigned int crc = 0;
	off_t file_len = 0;

	if (fseeko(fp, 0, SEEK_END) != 0)
		return -1;
	file_len = ftello(fp);

	if (file_len == (off_t) -1)
		return -1;

	if (fseeko(fp, 0, SEEK_SET) != 0)
		return -1;

	printf("Add CRC...\n");

	crc = filestream_crc(fp, file_len);
	if (ferror(fp))
		return -1;

	if (fseeko(fp, 0, SEEK_END) != 0 ||
		fwrite(&crc, 1, sizeof(crc), fp) != sizeof(crc))
		return -1;

	return 0;
}

int pack_update(const char* srcdir, const char* dstfile) {
	struct update_header header;
	FILE *fp = NULL, *out;
	int i, n;
	char buf[PATH_MAX];

	printf("------ PACKAGE ------\n");
	memset(&header, 0, sizeof(header));

	n = snprintf(buf, sizeof(buf), "%s/%s", srcdir, "parameter.txt");
	if (n < 0 || (size_t)n >= sizeof(buf)) {
		printf("Path is too long: %s\n", srcdir);
		return -1;
	}
	if (parse_parameter(buf))
		return -1;

	n = snprintf(buf, sizeof(buf), "%s/%s", srcdir, "package-file");
	if (n < 0 || (size_t)n >= sizeof(buf)) {
		printf("Path is too long: %s\n", srcdir);
		return -1;
	}
	if (get_packages(buf))
		return -1;

	fp = fopen(dstfile, "wb+");
	if (!fp)
	{
		printf("Can't open file \"%s\": %s\n", dstfile, strerror(errno));
		goto pack_failed;
	}

	if (fwrite(&header, sizeof(header), 1, fp) != 1)
		goto write_failed;

	for (i = 0; i < (int)package_image.num_package; ++i) {
		struct update_part *pack = &header.parts[i];
		strcpy(pack->name, package_image.packages[i].name);
		strcpy(pack->filename, package_image.packages[i].filename);
		pack->nand_addr = package_image.packages[i].nand_addr;
		pack->nand_size = package_image.packages[i].nand_size;

		if (strcmp(pack->filename, "SELF") == 0)
			continue;

		int j;

		for (j = 0; j < i; j++) {
			struct update_part *matching = &header.parts[j];
			if (strcmp(pack->filename, matching->filename) != 0)
				continue;

			pack->pos = matching->pos;
			pack->size = matching->size;
			pack->padded_size = matching->padded_size;

			printf("Re-using: name=%s from=%s filename=%s nand_addr=%u/%u pos=%u/%u/%u\n",
				pack->name, matching->name, pack->filename,
				pack->nand_addr, pack->nand_size,
				pack->pos, pack->size, pack->padded_size);
			break;
		}

		if (j == i) {
			n = snprintf(buf, sizeof(buf), "%s/%s", srcdir, pack->filename);
			if (n < 0 || (size_t)n >= sizeof(buf)) {
				printf("Path is too long: %s/%s\n", srcdir, pack->filename);
				goto pack_failed;
			}
			if (import_package(fp, pack, buf) != 0) {
				printf("Can't add file: %s\n", buf);
				goto pack_failed;
			}

			// for some reason the `padded_size` is aligned to be multiplied by 2048
			pack->padded_size = (pack->size + 2047) / 2048;

			printf("Added: name=%s path=%s nand_addr=%u/%u pos=%u/%u/%u\n", pack->name, buf,
				pack->nand_addr, pack->nand_size, pack->pos, pack->size, pack->padded_size);
		}

		/* Partition sizes in parameter.txt count 512-byte sectors, including for reused images. */
		if (pack->nand_size && pack->size > (uint64_t)pack->nand_size * 512) {
			fprintf(stderr, "%s (%u bytes) exceeds partition %s (%u sectors)\n",
				pack->filename, pack->size, pack->name, pack->nand_size);
			goto pack_failed;
		}
	}

	memcpy(header.magic, "RKAF", sizeof(header.magic));
	strcpy(header.manufacturer, package_image.manufacturer);
	strcpy(header.model, package_image.machine_model);
	strcpy(header.id, package_image.machine_id);
	header.length = ftell(fp);
	header.num_parts = package_image.num_package;
	header.version = package_image.version;

	for (i = header.num_parts - 1; i >= 0; --i)
	{
		if (strcmp(header.parts[i].filename, "SELF") == 0)
		{
			header.parts[i].size = header.length + 4;
			header.parts[i].padded_size = (header.parts[i].size + 511) / 512 *512;
		}
	}

	if (fseek(fp, 0, SEEK_SET) != 0 ||
		fwrite(&header, sizeof(header), 1, fp) != 1 ||
		append_crc(fp) != 0)
		goto write_failed;

	out = fp;
	fp = NULL;
	if (fclose(out) != 0)
		goto write_failed;

	printf("------ OK ------\n");

	return 0;

write_failed:
	printf("Can't write file: %s\n", dstfile);
pack_failed:
	if (fp)
	{
		fclose(fp);
	}
	return -1;
}

void usage(const char *appname) {
	const char *p = strrchr(appname, '/');
	p = p ? p + 1 : appname;

	printf("USAGE:\n"
			"\t%s <-pack|-unpack> <Src> <Dest>\n"
			"Example:\n"
			"\t%s -pack xxx update.img\tPack files\n"
			"\t%s -unpack update.img xxx\tunpack files\n", p, p, p);
}

int main(int argc, char** argv) {
	if (argc < 3) {
		usage(argv[0]);
		return 1;
	}

	if (strcmp(argv[1], "-pack") == 0 && argc == 4) {
		if (pack_update(argv[2], argv[3]) == 0)
			printf("Pack OK!\n");
		else {
			printf("Pack failed\n");
			return 1;
		}
	} else if (strcmp(argv[1], "-unpack") == 0 && argc == 4) {
		if (unpack_update(argv[2], argv[3]) == 0)
			printf("UnPack OK!\n");
		else {
			printf("UnPack failed\n");
			return 1;
		}
	} else
		usage(argv[0]);

	return 0;
}
