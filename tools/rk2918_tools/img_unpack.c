#include <stdio.h>
#include <errno.h>
#include <string.h>
#include <limits.h>
#include <time.h>
#include "rkrom_29xx.h"
#define OPENSSL_SUPPRESS_DEPRECATED
#include "md5.h"

int export_data(const char *filename, unsigned int offset, unsigned int length, FILE *fp)
{
	FILE *out_fp = NULL;
	unsigned char buffer[1024];

	out_fp = fopen(filename, "wb");
	if (!out_fp)
	{
		fprintf(stderr, "can't open output file \"%s\": %s\n",
			filename, strerror(errno));
		goto export_end;
	}

	if (fseek(fp, offset, SEEK_SET) != 0)
	{
		fprintf(stderr, "can't seek to %u: %s\n", offset, strerror(errno));
		goto export_end;
	}

	while (length > 0)
	{
		size_t readlen = length < sizeof(buffer) ? length : sizeof(buffer);
		readlen = fread(buffer, 1, readlen, fp);
		if (readlen == 0 || ferror(fp))
		{
			fprintf(stderr, "can't read data for \"%s\": %s\n",
				filename, ferror(fp) ? strerror(errno) : "unexpected end of file");
			goto export_end;
		}
		length -= readlen;
		if (fwrite(buffer, 1, readlen, out_fp) != readlen)
		{
			fprintf(stderr, "can't write \"%s\": %s\n", filename, strerror(errno));
			goto export_end;
		}
	}

	if (fclose(out_fp) != 0)
	{
		fprintf(stderr, "can't write \"%s\": %s\n", filename, strerror(errno));
		return -1;
	}
	return 0;
export_end:
	if (out_fp)
		fclose(out_fp);

	return -1;
}

int check_md5sum(FILE *fp, size_t length)
{
	char buf[1024];
	unsigned char md5sum[16];
	MD5_CTX md5_ctx;
	int i;

	if (fseek(fp, 0, SEEK_SET) != 0)
		return -1;

	MD5_Init(&md5_ctx);
	while (length > 0)
	{
		size_t readlen = length < sizeof(buf) ? length : sizeof(buf);
		readlen = fread(buf, 1, readlen, fp);
		if (readlen == 0 || ferror(fp))
			return -1;
		length -= readlen;
		MD5_Update(&md5_ctx, buf, readlen);
	}

	MD5_Final(md5sum, &md5_ctx);

	if (32 != fread(buf, 1, 32, fp))
		return -1;

	for (i = 0; i < 16; ++i)
	{
		snprintf(buf + 32 + i * 2, 3, "%02x", md5sum[i]);
	}

	if (strncasecmp(buf, buf + 32, 32) == 0)
		return 0;	

	return -1;
}

int unpack_rom(const char* filepath, const char *loaderfile, const char* romfile, const char *metafile)
{
	struct _rkfw_header rom_header;

	FILE *fp = fopen(filepath, "rb");
	if (!fp)
	{
		fprintf(stderr, "Can't open file %s\n, reason: %s\n", filepath, strerror(errno));
		goto unpack_fail;
	}


	if (1 != fread(&rom_header, sizeof(rom_header), 1, fp))
	{
		fprintf(stderr, "Can't read rom header: %s\n", filepath);
		goto unpack_fail;
	}

	if (strncmp(RK_ROM_HEADER_CODE, rom_header.head_code, sizeof(rom_header.head_code)) != 0)
	{
		fprintf(stderr, "Invalid rom file: %s\n", filepath);
		goto unpack_fail;
	}

	printf("rom version: %x.%x.%x\n",
		(rom_header.version >> 24) & 0xFF,
		(rom_header.version >> 16) & 0xFF,
		(rom_header.version) & 0xFFFF);

	printf("build time: %d-%02d-%02d %02d:%02d:%02d\n", 
		rom_header.year, rom_header.month, rom_header.day,
		rom_header.hour, rom_header.minute, rom_header.second);

	printf("chip: %x\n", rom_header.chip);

	printf("checking md5sum....");
	fflush(stdout);
	if (check_md5sum(fp, (size_t)rom_header.image_offset + rom_header.image_length) != 0)
	{
		printf("Not match!\n");
		goto unpack_fail;
	}
	printf("OK\n");

	if (export_data(loaderfile, rom_header.loader_offset, rom_header.loader_length, fp) != 0 ||
		export_data(romfile, rom_header.image_offset, rom_header.image_length, fp) != 0)
		goto unpack_fail;

	if (metafile)
	{
		FILE *meta_fp = fopen(metafile, "w");
		if (meta_fp)
		{
			fprintf(meta_fp, "chip=0x%x\n", rom_header.chip);
			fprintf(meta_fp, "code=0x%x\n", rom_header.code);
			fprintf(meta_fp, "build_time=%d-%02d-%02d %02d:%02d:%02d\n",
				rom_header.year, rom_header.month, rom_header.day,
				rom_header.hour, rom_header.minute, rom_header.second);
			int failed = ferror(meta_fp);
			if (fclose(meta_fp) != 0 || failed)
			{
				fprintf(stderr, "failed to save metadata to: %s\n", metafile);
				goto unpack_fail;
			}
			printf("metadata saved to: %s\n", metafile);
		}
		else
		{
			fprintf(stderr, "failed to save metadata to: %s\n", metafile);
			goto unpack_fail;
		}
	}

	fclose(fp);
	return 0;
unpack_fail:
	if (fp)
		fclose(fp);
	return -1;
}

int main(int argc, char **argv)
{
	if (argc != 4 && argc != 5)
	{
		fprintf(stderr, "usage: %s <source> <loader-dest> <rom-dest> [meta-dest]\n", argv[0]);
		return 1;
	}

	return unpack_rom(argv[1], argv[2], argv[3], argc == 5 ? argv[4] : NULL) == 0 ? 0 : 1;
}
