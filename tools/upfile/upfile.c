// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2025 @paxx12, @james-coder

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdbool.h>
#include <errno.h>
#include <limits.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <openssl/md5.h>
#include <sys/stat.h>
#include "helpers.h"

typedef struct __attribute__((packed)) {
  uint8_t magic[4];
  uint16_t magic_ver;
  uint16_t checksum;
  char version[24];
  char build_date[14];
  uint16_t files;
  uint32_t ext_offset; // UPFILE_EXT_ENTRY location, 0 if none (since 2.0.0)
  uint32_t ext_size;
  char reserved[8];
} UPFILE_HEADER;

typedef struct __attribute__((packed)) {
  uint16_t type;
  uint16_t checksum;
  uint64_t offset;
  uint32_t size;
  uint8_t md5[16];
} UPFILE_ENTRY;

// Extra file appended after the fixed entries (e.g. gd32h757.bin since 2.0.0),
// followed by its file name; the file data comes right after (not encoded)
typedef struct __attribute__((packed)) {
  uint16_t ver;
  uint16_t len; // bytes following this field, including the name
  uint16_t checksum;
  uint16_t type;
  uint16_t name_len;
  uint32_t offset;
  uint32_t size;
  uint8_t md5[16];
} UPFILE_EXT_ENTRY;

static const uint8_t UPFILE_MAGIC_BYTES[4] = {'S', 'N', 'M', 'K'};
#define UPFILE_EXT_VER 1
#define UPFILE_EXT_NAME_MAX 64
#define UPFILE_MAGIC_VER_DEFAULT 1
#define UPFILE_FILE_COUNT 4

static const char *FILE_TYPE_STRINGS[UPFILE_FILE_COUNT] = {
  "SOC_FW",
  "MCU1_FW",
  "MCU2_FW",
  "MCU_DESC"
};

static const char *FILE_NAMES[UPFILE_FILE_COUNT] = {
  "update.img",
  "at32f403a.bin",
  "at32f415.bin",
  "MCU_DESC"
};

static int read_ext(FILE *fp, const UPFILE_HEADER *header, int (*file_fnc)(const char *filename, void *data, size_t size), uint64_t *data_end) {
  uint32_t ext_size = be_to_host32(header->ext_size);
  if (ext_size < sizeof(UPFILE_EXT_ENTRY) || ext_size > sizeof(UPFILE_EXT_ENTRY) + UPFILE_EXT_NAME_MAX) {
    fprintf(stderr, "Invalid ext entry size: %u\n", ext_size);
    return -1;
  }

  uint32_t ext_offset = be_to_host32(header->ext_offset);
  if ((uint64_t)ext_offset > (uint64_t)LONG_MAX) {
    fprintf(stderr, "Invalid ext entry offset: %u\n", ext_offset);
    return -1;
  }

  uint8_t buf[sizeof(UPFILE_EXT_ENTRY) + UPFILE_EXT_NAME_MAX + 1] = {0};
  if (fseek(fp, (long)ext_offset, SEEK_SET) != 0) {
    perror("fseek");
    return -1;
  }
  if (!read_encoded_data(fp, buf, ext_size)) {
    fprintf(stderr, "Failed to read ext entry\n");
    return -1;
  }

  UPFILE_EXT_ENTRY *ext = (UPFILE_EXT_ENTRY *)buf;
  uint16_t checksum = ext->checksum;
  ext->checksum = 0;
  uint16_t calculated = calculate_checksum(buf, ext_size);
  ext->checksum = checksum;
  if (calculated != be_to_host16(checksum)) {
    fprintf(stderr, "Ext entry checksum mismatch: calculated 0x%04x, expected 0x%04x\n", calculated, be_to_host16(checksum));
    return -1;
  }

  uint16_t name_len = be_to_host16(ext->name_len);
  if (be_to_host16(ext->ver) != UPFILE_EXT_VER ||
      be_to_host16(ext->len) != ext_size - 4 ||
      sizeof(UPFILE_EXT_ENTRY) + name_len != ext_size) {
    fprintf(stderr, "Unsupported ext entry: ver %u, len %u, name_len %u\n",
      be_to_host16(ext->ver), be_to_host16(ext->len), name_len);
    return -1;
  }

  char *name = (char *)buf + sizeof(UPFILE_EXT_ENTRY);
  if (strchr(name, '/') || strlen(name) != name_len || name[0] == '.') {
    fprintf(stderr, "Invalid ext file name: %s\n", name);
    return -1;
  }

  uint32_t offset = be_to_host32(ext->offset);
  uint32_t size = be_to_host32(ext->size);
  if ((uint64_t)offset > (uint64_t)LONG_MAX ||
      (uint64_t)offset > UINT64_MAX - (uint64_t)size ||
      (uint64_t)offset + (uint64_t)size > (uint64_t)LONG_MAX ||
      (uint64_t)size > SIZE_MAX) {
    fprintf(stderr, "Ext file %s offset/size out of bounds\n", name);
    return -1;
  }
  printf("Ext Entry:\n");
  printf("  Name:\t\t%s\n", name);
  printf("  Type:\t\t%u\n", be_to_host16(ext->type));
  printf("  Offset:\t0x%08x\n", offset);
  printf("  Size:\t\t%u\n", size);
  printf("  Checksum:\t0x%04x\n", be_to_host16(ext->checksum));
  printf("  MD5:\t\t");
  for (size_t j = 0; j < sizeof(ext->md5); j++) {
    printf("%02x", (uint8_t)ext->md5[j]);
  }
  printf("\n");

  if (fseek(fp, (long)offset, SEEK_SET) != 0) {
    perror("fseek");
    return -1;
  }
  uint8_t *data = malloc(size ? (size_t)size : 1);
  if (!data) {
    perror("malloc");
    return -1;
  }
  if (size > 0 && fread(data, 1, size, fp) != size) {
    fprintf(stderr, "Failed to read data for ext file %s\n", name);
    free(data);
    return -1;
  }
  if (!validate_md5(data, size, ext->md5)) {
    fprintf(stderr, "Ext file %s MD5 validation failed\n", name);
    free(data);
    return -1;
  }

  uint64_t ext_data_end = (uint64_t)offset + (uint64_t)size;
  if (ext_data_end > *data_end) {
    *data_end = ext_data_end;
  }

  if (file_fnc) {
    char ext_info[UPFILE_EXT_NAME_MAX + 16];
    int ext_info_len = snprintf(ext_info, sizeof(ext_info), "%u %s\n", be_to_host16(ext->type), name);
    if (file_fnc("UPFILE_EXT", ext_info, ext_info_len) != 0 || file_fnc(name, data, size) != 0) {
      free(data);
      return -1;
    }
  }
  free(data);
  return 0;
}

static int info(const char *infile, const char *outdir, int (*file_fnc)(const char *filename, void *data, size_t size)) {
  FILE *fp = fopen(infile, "rb");
  if (!fp) {
    perror("fopen");
    return -1;
  }

  if (outdir) {
    mkdir(outdir, 0755);
    int ret = chdir(outdir);
    if (ret != 0) {
      perror("chdir");
      goto error;
    }
  }

  UPFILE_HEADER header;
  if (!read_encoded_data(fp, &header, sizeof(UPFILE_HEADER))) {
    fprintf(stderr, "Failed to read header\n");
    goto error;
  }
  if (memcmp(header.magic, UPFILE_MAGIC_BYTES, sizeof(header.magic)) != 0) {
    fprintf(stderr, "Invalid magic: 0x%02x%02x%02x%02x\n",
      header.magic[0], header.magic[1], header.magic[2], header.magic[3]);
    goto error;
  }
  if (!validate_checksum(&header, sizeof(UPFILE_HEADER), &header.checksum)) {
    fprintf(stderr, "Header checksum validation failed\n");
    goto error;
  }

  printf("UPFILE Header:\n");
  printf("  Magic:\t%.4s\n", (const char *)header.magic);
  printf("  Magic Ver:\t0x%04x\n", be_to_host16(header.magic_ver));
  printf("  Version:\t%.*s\n", (int)sizeof(header.version), header.version);
  printf("  Build Date:\t%.*s\n", (int)sizeof(header.build_date), header.build_date);
  printf("  Checksum:\t0x%04x\n", be_to_host16(header.checksum));
  printf("  Files:\t%u\n", be_to_host16(header.files));

  if (file_fnc) {
    char magic_ver[8];
    int magic_ver_len = snprintf(magic_ver, sizeof(magic_ver), "%u", be_to_host16(header.magic_ver));
    if (file_fnc("UPFILE_MAGIC_VER", magic_ver, magic_ver_len) != 0 ||
        file_fnc("UPFILE_RESERVED", header.reserved, sizeof(header.reserved)) != 0 ||
        file_fnc("UPFILE_VERSION", header.version, trim_right(header.version, sizeof(header.version))) != 0 ||
        file_fnc("UPFILE_BUILD_DATE", header.build_date, trim_right(header.build_date, sizeof(header.build_date))) != 0) {
      goto error;
    }
  }

  uint16_t files = be_to_host16(header.files);

  if (files > UPFILE_FILE_COUNT) {
    fprintf(stderr, "Too many files found: %u\n", files);
    goto error;
  }

  uint64_t data_end = 0;
  for (uint16_t i = 0; i < files; i++) {
    UPFILE_ENTRY entry;
    if (fseek(fp, sizeof(UPFILE_HEADER) + i * sizeof(UPFILE_ENTRY), SEEK_SET) != 0) {
      perror("fseek");
      goto error;
    }
    if (!read_encoded_data(fp, &entry, sizeof(UPFILE_ENTRY))) {
      fprintf(stderr, "Failed to read file entry %u\n", i);
      goto error;
    }
    if (!validate_checksum(&entry, sizeof(UPFILE_ENTRY), &entry.checksum)) {
      fprintf(stderr, "File entry %u checksum validation failed\n", i);
      goto error;
    }
    uint16_t entry_type = be_to_host16(entry.type);
    if (entry_type != i) {
      fprintf(stderr, "File entry %u has unexpected type %u\n", i, entry_type);
      goto error;
    }
    uint64_t entry_offset = be_to_host64(entry.offset);
    uint32_t entry_size = be_to_host32(entry.size);
    if (entry_offset > (uint64_t)LONG_MAX ||
        entry_offset > UINT64_MAX - (uint64_t)entry_size ||
        entry_offset + (uint64_t)entry_size > (uint64_t)LONG_MAX ||
        (uint64_t)entry_size > SIZE_MAX) {
      fprintf(stderr, "File entry %u offset/size out of bounds\n", i);
      goto error;
    }
    uint64_t entry_end = entry_offset + (uint64_t)entry_size;
    if (entry_end > data_end) {
      data_end = entry_end;
    }
    printf("File Entry %u:\n", i);
    printf("  Type:\t\t%u\n", entry_type);
    printf("  Offset:\t0x%016llx\n", (unsigned long long)entry_offset);
    printf("  Size:\t\t%u\n", entry_size);
    printf("  Checksum:\t0x%04x\n", be_to_host16(entry.checksum));
    printf("  MD5:\t\t");
    for (size_t j = 0; j < sizeof(entry.md5); j++) {
      printf("%02x", (uint8_t)entry.md5[j]);
    }
    printf("\n");

    if (fseek(fp, (long)entry_offset, SEEK_SET) != 0) {
      perror("fseek");
      goto error;
    }

    uint8_t *data = malloc(entry_size ? (size_t)entry_size : 1);
    if (!data) {
      perror("malloc");
      goto error;
    }

    if (entry_size > 0 && fread(data, 1, entry_size, fp) != entry_size) {
      fprintf(stderr, "Failed to read data for file entry %u\n", i);
      free(data);
      goto error;
    }

    if (!validate_md5(data, entry_size, entry.md5)) {
      fprintf(stderr, "File entry %u MD5 validation failed\n", i);
      free(data);
      goto error;
    }

    if (file_fnc && file_fnc(FILE_NAMES[i], data, entry_size) != 0) {
      free(data);
      goto error;
    }
    free(data);
  }

  if (header.ext_size && read_ext(fp, &header, file_fnc, &data_end) != 0) {
    goto error;
  }

  if (file_fnc) {
    if (fseek(fp, 0, SEEK_END) != 0) {
      perror("fseek");
      goto error;
    }
    long file_end = ftell(fp);
    if (file_end < 0 || (uint64_t)file_end < data_end) {
      fprintf(stderr, "Invalid UPFILE length while reading trailing data\n");
      goto error;
    }

    uint64_t trailing_len = (uint64_t)file_end - data_end;
    if (trailing_len > SIZE_MAX) {
      fprintf(stderr, "UPFILE trailing data is too large to unpack\n");
      goto error;
    }
    if (trailing_len > 0) {
      size_t trailing_size = (size_t)trailing_len;
      uint8_t *trailing_data = malloc(trailing_size);
      if (!trailing_data) {
        perror("malloc");
        goto error;
      }
      if (fseek(fp, (long)data_end, SEEK_SET) != 0) {
        perror("fseek");
        free(trailing_data);
        goto error;
      }
      if (fread(trailing_data, 1, trailing_size, fp) != trailing_size) {
        fprintf(stderr, "Failed to read UPFILE trailing data\n");
        free(trailing_data);
        goto error;
      }
      if (file_fnc("UPFILE_TRAILING", trailing_data, trailing_size) != 0) {
        free(trailing_data);
        goto error;
      }
      free(trailing_data);
    }
  }

  fclose(fp);
  return 0;

error:
  fclose(fp);
  return -1;
}

static int unpack_file(const char *filename, void *data, size_t size) {
  FILE *outfp = fopen(filename, "wb");
  if (!outfp) {
    perror("fopen");
    return -1;
  }
  int rc = 0;
  if (fwrite(data, 1, size, outfp) != size) {
    fprintf(stderr, "Failed to write to %s\n", filename);
    rc = -1;
  } else {
    printf("Extracted %s (%zu bytes)\n", filename, size);
  }
  if (fclose(outfp) != 0) {
    perror("fclose");
    rc = -1;
  }
  return rc;
}

static int unpack(const char *infile, const char *outdir) {
  return info(infile, outdir, unpack_file);
}

static int pack_file(FILE *outfp, int index, int type, const char *filename, uint64_t *data_offset) {
  printf("Packing file %s as type %d\n", filename, type);
  // Read input file
  FILE *infp = fopen(filename, "rb");
  if (!infp) {
    perror("fopen");
    return -1;
  }
  if (fseek(infp, 0, SEEK_END) != 0) {
    perror("fseek");
    fclose(infp);
    return -1;
  }
  long raw_size = ftell(infp);
  if (raw_size < 0 || (uint64_t)raw_size > UINT32_MAX || (uint64_t)raw_size > SIZE_MAX) {
    fprintf(stderr, "Invalid size for %s\n", filename);
    fclose(infp);
    return -1;
  }
  if (fseek(infp, 0, SEEK_SET) != 0) {
    perror("fseek");
    fclose(infp);
    return -1;
  }
  size_t file_size = (size_t)raw_size;
  uint8_t *file_data = malloc(file_size ? file_size : 1);
  if (!file_data) {
    perror("malloc");
    fclose(infp);
    return -1;
  }
  if (file_size > 0 && fread(file_data, 1, file_size, infp) != file_size) {
    fprintf(stderr, "Failed to read %s\n", filename);
    free(file_data);
    fclose(infp);
    return -1;
  }
  fclose(infp);

  if (*data_offset > (uint64_t)LONG_MAX ||
      *data_offset > UINT64_MAX - (uint64_t)file_size ||
      *data_offset + (uint64_t)file_size > (uint64_t)LONG_MAX) {
    fprintf(stderr, "Output offset overflow while packing %s\n", filename);
    goto error_data;
  }

  // Create file entry
  UPFILE_ENTRY entry = {0};
  entry.type = host_to_be16((uint16_t)type);
  entry.offset = host_to_be64(*data_offset);
  entry.size = host_to_be32((uint32_t)file_size);
  calculate_md5(file_data, file_size, entry.md5);
  entry.checksum = host_to_be16(calculate_checksum(&entry, sizeof(UPFILE_ENTRY)));

  // Write file entry
  if (fseek(outfp, (long)(sizeof(UPFILE_HEADER) + (size_t)index * sizeof(UPFILE_ENTRY)), SEEK_SET) != 0) {
    perror("fseek");
    goto error_data;
  }
  if (!write_encoded_data(outfp, &entry, sizeof(UPFILE_ENTRY))) {
    fprintf(stderr, "Failed to write file entry for %s\n", filename);
    goto error_data;
  }

  // Write file data
  if (fseek(outfp, (long)*data_offset, SEEK_SET) != 0) {
    perror("fseek");
    goto error_data;
  }
  if (file_size > 0 && fwrite(file_data, 1, file_size, outfp) != file_size) {
    fprintf(stderr, "Failed to write data for %s\n", filename);
    goto error_data;
  }

  *data_offset += (uint64_t)file_size;
  free(file_data);
  return 0;

error_data:
  free(file_data);
  return -1;
}

static int pack_ext(FILE *outfp, UPFILE_HEADER *header, const char *ext_info, uint64_t *data_offset) {
  unsigned type;
  char name[UPFILE_EXT_NAME_MAX + 1];
  if (sscanf(ext_info, "%u %64s", &type, name) != 2 || type > UINT16_MAX) {
    fprintf(stderr, "Invalid UPFILE_EXT: %s\n", ext_info);
    return -1;
  }
  printf("Packing ext file %s as type %u\n", name, type);

  FILE *infp = fopen(name, "rb");
  if (!infp) {
    perror("fopen");
    return -1;
  }
  if (fseek(infp, 0, SEEK_END) != 0) {
    perror("fseek");
    fclose(infp);
    return -1;
  }
  long raw_size = ftell(infp);
  if (raw_size < 0 || (uint64_t)raw_size > UINT32_MAX || (uint64_t)raw_size > SIZE_MAX) {
    fprintf(stderr, "Invalid size for %s\n", name);
    fclose(infp);
    return -1;
  }
  if (fseek(infp, 0, SEEK_SET) != 0) {
    perror("fseek");
    fclose(infp);
    return -1;
  }
  size_t file_size = (size_t)raw_size;
  uint8_t *file_data = malloc(file_size ? file_size : 1);
  if (!file_data) {
    perror("malloc");
    fclose(infp);
    return -1;
  }
  if (file_size > 0 && fread(file_data, 1, file_size, infp) != file_size) {
    fprintf(stderr, "Failed to read %s\n", name);
    free(file_data);
    fclose(infp);
    return -1;
  }
  fclose(infp);

  size_t name_len = strlen(name);
  size_t ext_size = sizeof(UPFILE_EXT_ENTRY) + name_len;
  if (*data_offset > UINT32_MAX ||
      *data_offset > (uint64_t)LONG_MAX ||
      (uint64_t)ext_size > UINT32_MAX - *data_offset ||
      *data_offset + (uint64_t)ext_size > UINT64_MAX - (uint64_t)file_size ||
      *data_offset + (uint64_t)ext_size + (uint64_t)file_size > (uint64_t)LONG_MAX) {
    fprintf(stderr, "Output offset overflow while packing ext file %s\n", name);
    goto error_data;
  }

  uint8_t buf[sizeof(UPFILE_EXT_ENTRY) + UPFILE_EXT_NAME_MAX] = {0};
  UPFILE_EXT_ENTRY *ext = (UPFILE_EXT_ENTRY *)buf;
  ext->ver = host_to_be16(UPFILE_EXT_VER);
  ext->len = host_to_be16((uint16_t)(ext_size - 4));
  ext->type = host_to_be16((uint16_t)type);
  ext->name_len = host_to_be16((uint16_t)name_len);
  ext->offset = host_to_be32((uint32_t)(*data_offset + (uint64_t)ext_size));
  ext->size = host_to_be32((uint32_t)file_size);
  calculate_md5(file_data, file_size, ext->md5);
  memcpy(buf + sizeof(UPFILE_EXT_ENTRY), name, name_len);
  ext->checksum = host_to_be16(calculate_checksum(buf, ext_size));

  header->ext_offset = host_to_be32((uint32_t)*data_offset);
  header->ext_size = host_to_be32((uint32_t)ext_size);

  if (fseek(outfp, (long)*data_offset, SEEK_SET) != 0) {
    perror("fseek");
    goto error_data;
  }
  if (!write_encoded_data(outfp, buf, ext_size)) {
    fprintf(stderr, "Failed to write ext entry for %s\n", name);
    goto error_data;
  }
  if (file_size > 0 && fwrite(file_data, 1, file_size, outfp) != file_size) {
    fprintf(stderr, "Failed to write data for %s\n", name);
    goto error_data;
  }

  *data_offset += (uint64_t)ext_size + (uint64_t)file_size;
  free(file_data);
  return 0;

error_data:
  free(file_data);
  return -1;
}

static int read_string_from_file(const char *filename, char *buffer, size_t buffer_size) {
  FILE *fp = fopen(filename, "r");
  if (!fp) {
    return -1;
  }
  memset(buffer, 0, buffer_size);
  size_t n = fread(buffer, 1, buffer_size, fp);
  (void)n;
  if (ferror(fp)) {
    fclose(fp);
    return -1;
  }
  int extra = fgetc(fp);
  while (extra == '\n' || extra == '\r' || extra == ' ' || extra == '\t') {
    extra = fgetc(fp);
  }
  bool read_err = ferror(fp) != 0;
  bool overflow = extra != EOF;
  fclose(fp);
  if (read_err) {
    return -1;
  }
  if (overflow) {
    fprintf(stderr, "Error: %s exceeds maximum length of %zu bytes\n", filename, buffer_size);
    return -1;
  }
  trim_right(buffer, buffer_size);
  return 0;
}

static int read_cstring_from_file(const char *filename, char *buffer, size_t buffer_size) {
  if (buffer_size == 0) {
    return -1;
  }
  int rc = read_string_from_file(filename, buffer, buffer_size - 1);
  if (rc == 0) {
    buffer[buffer_size - 1] = '\0';
  }
  return rc;
}

static int read_fixed_metadata(const char *filename, void *buffer, size_t size,
                               const void *default_value) {
  FILE *fp = fopen(filename, "rb");
  if (!fp) {
    if (errno == ENOENT) {
      memcpy(buffer, default_value, size);
      return 0;
    }
    perror(filename);
    return -1;
  }

  size_t bytes = fread(buffer, 1, size, fp);
  int trailing = fgetc(fp);
  bool invalid = bytes != size || trailing != EOF || ferror(fp);
  fclose(fp);
  if (invalid) {
    fprintf(stderr, "Error: %s must contain exactly %zu bytes\n", filename, size);
    return -1;
  }
  return 0;
}

static int append_trailing(FILE *outfp) {
  FILE *infp = fopen("UPFILE_TRAILING", "rb");
  if (!infp) {
    if (errno == ENOENT) {
      return 0;
    }
    perror("fopen UPFILE_TRAILING");
    return -1;
  }

  if (fseek(outfp, 0, SEEK_END) != 0) {
    perror("fseek");
    fclose(infp);
    return -1;
  }

  uint8_t buffer[8192];
  size_t bytes;
  while ((bytes = fread(buffer, 1, sizeof(buffer), infp)) > 0) {
    if (fwrite(buffer, 1, bytes, outfp) != bytes) {
      fprintf(stderr, "Failed to append UPFILE trailing data\n");
      fclose(infp);
      return -1;
    }
  }

  bool read_error = ferror(infp);
  fclose(infp);
  if (read_error) {
    fprintf(stderr, "Failed to read UPFILE trailing data\n");
    return -1;
  }
  return 0;
}

static int pack(const char *outfile, const char *indir) {
  FILE *outfp = fopen(outfile, "wb");
  if (!outfp) {
    perror("fopen");
    return -1;
  }

  if (indir) {
    int ret = chdir(indir);
    if (ret != 0) {
      perror("chdir");
      goto error;
    }
  }

  // Create upfile header
  UPFILE_HEADER header = {0};
  memcpy(header.magic, UPFILE_MAGIC_BYTES, sizeof(header.magic));
  header.magic_ver = host_to_be16(UPFILE_MAGIC_VER_DEFAULT);
  char magic_ver[8];
  if (read_cstring_from_file("UPFILE_MAGIC_VER", magic_ver, sizeof(magic_ver)) == 0) {
    header.magic_ver = host_to_be16((uint16_t)strtoul(magic_ver, NULL, 10));
  }
  char default_reserved[sizeof(header.reserved)] = {0};
  if (read_fixed_metadata("UPFILE_RESERVED", header.reserved,
                          sizeof(header.reserved), default_reserved) != 0) {
    goto error;
  }
  header.files = host_to_be16(UPFILE_FILE_COUNT);
  if (read_string_from_file("UPFILE_VERSION", header.version, sizeof(header.version)) != 0) {
    fprintf(stderr, "Error: failed to read UPFILE_VERSION\n");
    goto error;
  }
  if (read_string_from_file("UPFILE_BUILD_DATE", header.build_date, sizeof(header.build_date)) != 0) {
    fprintf(stderr, "Error: failed to read UPFILE_BUILD_DATE\n");
    goto error;
  }

  printf("Packing UPFILE with %d files\n", UPFILE_FILE_COUNT);

  uint64_t data_offset = sizeof(UPFILE_HEADER) + UPFILE_FILE_COUNT * sizeof(UPFILE_ENTRY);

  for (int i = 0; i < UPFILE_FILE_COUNT; i++) {
    int ret = pack_file(outfp, i, i, FILE_NAMES[i], &data_offset);
    if (ret != 0) {
      goto error;
    }
  }

  char ext_info[UPFILE_EXT_NAME_MAX + 16];
  if (read_cstring_from_file("UPFILE_EXT", ext_info, sizeof(ext_info)) == 0) {
    if (pack_ext(outfp, &header, ext_info, &data_offset) != 0) {
      goto error;
    }
  }

  if (append_trailing(outfp) != 0) {
    goto error;
  }

  header.checksum = host_to_be16(calculate_checksum(&header, sizeof(UPFILE_HEADER)));

  // Write upfile header last, it references the ext entry
  if (fseek(outfp, 0, SEEK_SET) != 0) {
    perror("fseek");
    goto error;
  }
  if (!write_encoded_data(outfp, &header, sizeof(UPFILE_HEADER))) {
    fprintf(stderr, "Failed to write header\n");
    goto error;
  }

  if (fclose(outfp) != 0) {
    perror("fclose");
    return -1;
  }

  printf("Packed UPFILE to %s\n", outfile);
  return 0;

error:
  fclose(outfp);
  return -1;
}

int main(int argc, char *argv[]) {
  if (argc == 3 && strcmp(argv[1], "info") == 0) {
    return info(argv[2], NULL, NULL);
  } else if ((argc == 3 || argc == 4) && strcmp(argv[1], "unpack") == 0) {
    return unpack(argv[2], argc == 4 ? argv[3] : NULL);
  } else if ((argc == 3 || argc == 4) && strcmp(argv[1], "pack") == 0) {
    return pack(argv[2], argc == 4 ? argv[3] : NULL);
  }

  fprintf(stderr, "Usage: %s info <upfile>\n", argv[0]);
  fprintf(stderr, "       %s unpack <upfile> [outdir]\n", argv[0]);
  fprintf(stderr, "       %s pack <outfile> [indir]\n", argv[0]);
  return -1;
}
