/* The launcher's picture for each character: the 1-up of the selected game.
 *
 * Mega Man's face is read from the player's own ROM when the launcher needs
 * it. In all six games it is two 8x8 tiles, mirrored to 16x16. Proto Man's is
 * part of the sheet that his mod package brings. */
#include <stdio.h>
#include <string.h>
#include "cyc_protoman_atlas.h"
#include "cyc_titles.h"
#include "characters_sheet.h"   /* generated: PROTO_SHEET, PROTO_JUMP */

typedef struct {
    const char *title;
    long top, bottom;            /* tiles, after the 16-byte header */
    uint32_t colors[2][3];       /* 0xAARRGGBB for 1, 2 and 3; 0 is transparent */
} Face;

#define BLACK 0xFF000000u
#define WHITE 0xFFFFFFFFu
#define BLUE  0xFF1751FFu
#define CYAN  0xFF36C9FFu
#define SKIN  0xFFF5DD88u
static const Face faces[] = {
    { "mm1", 0x0ACD0, 0x0ACE0, { { CYAN, BLUE, BLACK }, { WHITE, 0xFFDBED7Bu, BLACK } } },
    { "mm2", 0x018D0, 0x018E0, { { BLACK, CYAN, BLUE }, { BLACK, WHITE, SKIN } } },
    { "mm3", 0x406D0, 0x406E0, { { BLACK, CYAN, BLUE }, { BLACK, WHITE, SKIN } } },
    { "mm4", 0x008F0, 0x008E0, { { BLACK, CYAN, BLUE }, { BLACK, WHITE, SKIN } } },
    { "mm5", 0x410C0, 0x410D0, { { BLACK, CYAN, BLUE }, { BLACK, WHITE, SKIN } } },
    { "mm6", 0x00980, 0x00970, { { BLACK, CYAN, BLUE }, { BLACK, WHITE, SKIN } } },
};

static int mega_man(const char *rom, uint32_t out[256]) {
    const CycTitle *title = cyc_title_current();
    const Face *face = NULL;
    uint8_t tile[2][16];
    FILE *f;
    int ok;
    for (size_t i = 0; title && i < sizeof faces / sizeof faces[0]; i++)
        if (!strcmp(faces[i].title, title->name)) face = &faces[i];
    if (!face || !rom || !rom[0] || !(f = fopen(rom, "rb"))) return 0;
    ok = !fseek(f, 16 + face->top, SEEK_SET) && fread(tile[0], 1, 16, f) == 16 &&
         !fseek(f, 16 + face->bottom, SEEK_SET) && fread(tile[1], 1, 16, f) == 16;
    fclose(f);
    if (!ok) return 0;
    for (int y = 0; y < 16; y++) for (int x = 0; x < 8; x++) {
        const uint8_t *t = tile[y >> 3];
        int c = ((t[y & 7] >> (7 - x)) & 1) | (((t[8 + (y & 7)] >> (7 - x)) & 1) << 1);
        out[y * 16 + x] = out[y * 16 + 15 - x] = c ? face->colors[y >> 3][c - 1] : 0;
    }
    return 1;
}

int cyc_title_character_icon(const char *rom, int character, uint32_t out[256]) {
    static CycProtoAtlas atlas;
    static int loaded;
    char why[160];
    if (!character) return mega_man(rom, out);
    if (!loaded) loaded = cyc_protoman_atlas_load(&atlas, PROTO_SHEET, sizeof PROTO_SHEET, PROTO_JUMP, sizeof PROTO_JUMP,
                                                  why, sizeof why) ? 1 : -1;
    if (loaded < 0) return 0;
    memcpy(out, atlas.portrait, sizeof atlas.portrait);
    return 1;
}
