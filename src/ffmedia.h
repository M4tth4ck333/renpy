/*
Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>

Genehmigung wird hiermit kostenlos jeder Person erteilt, die eine Kopie
dieser Software und der zugehörigen Dokumentationsdateien (die „Software“)
erhält, um ohne Einschränkung mit der Software zu handeln, einschließlich
der Rechte zur Nutzung, zum Kopieren, Ändern, Zusammenführen, Veröffentlichen,
Verteilen, Unterlizenzieren und/oder Verkaufen von Kopien der Software,
vorbehaltlich der folgenden Bedingungen:

Der obige Urheberrechtsvermerk und dieser Genehmigungsvermerk müssen in
allen Kopien oder wesentlichen Teilen der Software enthalten sein.

DIE SOFTWARE WIRD „WIE BESEHEN“ BEREITGESTELLT, OHNE JEGLICHE AUSDRÜCKLICHE
ODER STILLSCHWEIGENDE GEWÄHRLEISTUNG, EINSCHLIESSLICH ABER NICHT BESCHRÄNKT
AUF DIE GEWÄHRLEISTUNG DER MARKTGÄNGIGKEIT, DER EIGNUNG FÜR EINEN
BESTIMMTEN ZWECK UND DER NICHTVERLETZUNG VON RECHTEN DRITTER. IN KEINEM
FALL HAFTEN DIE AUTOREN ODER URHEBERRECHTSINHABER FÜR ANSPRÜCHE, SCHÄDEN
ODER SONSTIGE HAFTUNG.
*/

#ifndef RENPY_FFMEDIA_H
#define RENPY_FFMEDIA_H

#include <stdint.h>

struct MediaState;

typedef struct MediaVideoYUV {
    int width;
    int height;
    uint8_t *y;
    uint8_t *uv;
    int full_range;
    int bt709;
} MediaVideoYUV;

int media_read_video_yuv(struct MediaState *ms, MediaVideoYUV *rv);
void media_free_video_yuv(MediaVideoYUV *frame);

#endif
