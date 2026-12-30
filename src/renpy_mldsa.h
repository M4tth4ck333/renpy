/*
 * Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>
 *
 * Genehmigung wird hiermit kostenlos jeder Person erteilt, die eine Kopie
 * dieser Software und der zugehörigen Dokumentationsdateien (die „Software“)
 * erhält, um ohne Einschränkung mit der Software zu handeln, einschließlich
 * der Rechte zur Nutzung, zum Kopieren, Ändern, Zusammenführen, Veröffentlichen,
 * Verteilen, Unterlizenzieren und/oder Verkaufen von Kopien der Software,
 * vorbehaltlich der folgenden Bedingungen:
 *
 * Der obige Urheberrechtsvermerk und dieser Genehmigungsvermerk müssen in
 * allen Kopien oder wesentlichen Teilen der Software enthalten sein.
 *
 * DIE SOFTWARE WIRD „WIE BESEHEN“ BEREITGESTELLT, OHNE JEGLICHE AUSDRÜCKLICHE
 * ODER STILLSCHWEIGENDE GEWÄHRLEISTUNG, EINSCHLIESSLICH ABER NICHT BESCHRÄNKT
 * AUF DIE GEWÄHRLEISTUNG DER MARKTGÄNGIGKEIT, DER EIGNUNG FÜR EINEN
 * BESTIMMTEN ZWECK UND DER NICHTVERLETZUNG VON RECHTEN DRITTER. IN KEINEM
 * FALL HAFTEN DIE AUTOREN ODER URHEBERRECHTSINHABER FÜR ANSPRÜCHE, SCHÄDEN
 * ODER SONSTIGE HAFTUNG.
 */

/*
 * Baut die vendorierte Bibliothek mldsa-native (in mldsa-native/) als Teil
 * der Übersetzungseinheit, die diese Datei einbindet, konfiguriert für
 * ML-DSA-65. Wird von renpy/mldsa.pyx eingebunden und sollte nirgendwo sonst
 * inkludiert werden.
 */

#ifndef RENPY_MLDSA_H
#define RENPY_MLDSA_H

/* Parametersatz. Ren'Py unterstützt ausschließlich ML-DSA-65. */
#define MLD_CONFIG_PARAMETER_SET 65

/* Präfix der API-Funktionen, z. B. renpy_mldsa_verify. */
#define MLD_CONFIG_NAMESPACE_PREFIX renpy_mldsa

/*
 * Die Bibliothek bindet ihre Konfigurationsdatei über einen bloßen Namen ein,
 * der nur gefunden wird, wenn ihr Verzeichnis im Include-Pfad liegt. Hier wird
 * der Pfad relativ zu src/ angegeben, sodass kein zusätzlicher Include-Pfad
 * nötig ist.
 */
#define MLD_CONFIG_FILE "mldsa-native/mldsa_native_config.h"

/*
 * Lässt die Funktionen aus, die ein vom Aufrufer bereitgestelltes
 * randombytes() aufrufen. Entropie wird den verbleibenden Funktionen übergeben.
 */
#define MLD_CONFIG_NO_RANDOMIZED_API

/*
 * Macht jedes Symbol der Bibliothek static, damit es keine Konflikte mit
 * anderem Code gibt, der in dasselbe Binary gelinkt wird.
 */
#define MLD_CONFIG_INTERNAL_API_QUALIFIER static
#define MLD_CONFIG_EXTERNAL_API_QUALIFIER static

#include "mldsa-native/mldsa_native.c"

/*
 * Am Ende von mldsa_native.c werden die Makros der Bibliothek (inkl.
 * Größenkonstanten und API-Funktionsnamen) per #undef entfernt. Ein erneutes
 * Einbinden des Headers definiert sie wieder.
 */
#include "mldsa-native/mldsa_native.h"

#endif /* RENPY_MLDSA_H */
