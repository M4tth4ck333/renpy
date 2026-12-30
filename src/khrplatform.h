#ifndef __khrplatform_h_
#define __khrplatform_h_

/*
** Copyright (c) 2008-2018 The Khronos Group Inc.
**
** Genehmigung wird hiermit kostenlos jeder Person erteilt, die eine Kopie
** dieser Software und/oder der zugehörigen Dokumentationsdateien (die
** „Materialien“) erhält, um ohne Einschränkung mit den Materialien zu handeln,
** einschließlich der Rechte zur Nutzung, zum Kopieren, Ändern, Zusammenführen,
** Veröffentlichen, Verteilen, Unterlizenzieren und/oder Verkaufen von Kopien
** der Materialien sowie der Erlaubnis, Personen, denen die Materialien
** zur Verfügung gestellt werden, dies unter den folgenden Bedingungen zu
** gestatten:
**
** Der obige Urheberrechtsvermerk und dieser Genehmigungsvermerk müssen in
** allen Kopien oder wesentlichen Teilen der Materialien enthalten sein.
**
** DIE MATERIALIEN WERDEN „WIE BESEHEN“ BEREITGESTELLT, OHNE JEGLICHE
** AUSDRÜCKLICHE ODER STILLSCHWEIGENDE GEWÄHRLEISTUNG, EINSCHLIESSLICH ABER
** NICHT BESCHRÄNKT AUF DIE GEWÄHRLEISTUNG DER MARKTGÄNGIGKEIT, DER EIGNUNG
** FÜR EINEN BESTIMMTEN ZWECK UND DER NICHTVERLETZUNG VON RECHTEN DRITTER.
** IN KEINEM FALL HAFTEN DIE AUTOREN ODER URHEBERRECHTSINHABER FÜR ANSPRÜCHE,
** SCHÄDEN ODER SONSTIGE HAFTUNG.
*/

/* Plattformspezifische Typen und Definitionen von Khronos.
 *
- Die Master-Kopie von khrplatform.h wird im Khronos-EGL-Registry-Repository
- unter https://github.com/KhronosGroup/EGL-Registry gepflegt.
- Die letzte inhaltliche Änderung an khrplatform.h erfolgte unter Commit-ID:
-      67a3e0864c2d75ea5287b9f3d2eb74a745936692
 *
- Anwender dürfen diese Datei an ihre Plattform anpassen und werden ermutigt,
- plattformspezifische Änderungen per Pull Request oder Issue im oben genannten
- Repository einzureichen, damit sie in künftige Versionen einfließen können.
 *
- Hinweise zur Ablage im System und zur Verwendung enthalten die
- Implementer's Guidelines:
-    http://www.khronos.org/registry/implementers_guide.pdf
 *
- Diese Datei sollte von Khronos-Client-API-Headern, die ihre Typen und
- Makros verwenden, als
-        #include <KHR/khrplatform.h>
- eingebunden werden.
 *
- Die Typen in khrplatform.h sollten nur zur Definition API-spezifischer Typen
- verwendet werden.
 *
- In khrplatform.h definierte Typen:
-    khronos_int8_t              vorzeichenbehaftet   8  Bit
-    khronos_uint8_t             vorzeichenlos        8  Bit
-    khronos_int16_t             vorzeichenbehaftet   16 Bit
-    khronos_uint16_t            vorzeichenlos        16 Bit
-    khronos_int32_t             vorzeichenbehaftet   32 Bit
-    khronos_uint32_t            vorzeichenlos        32 Bit
-    khronos_int64_t             vorzeichenbehaftet   64 Bit
-    khronos_uint64_t            vorzeichenlos        64 Bit
-    khronos_intptr_t            vorzeichenbehaftet   Zeigerbreite
-    khronos_uintptr_t           vorzeichenlos        Zeigerbreite
-    khronos_ssize_t             vorzeichenbehaftet   Größe
-    khronos_usize_t             vorzeichenlos        Größe
-    khronos_float_t             vorzeichenbehaftet   32-Bit-Gleitkommazahl
-    khronos_time_ns_t           vorzeichenlos        64-Bit-Zeit in Nanosekunden
-    khronos_utime_nanoseconds_t vorzeichenlos        Zeitspanne oder absolute Zeit
-                                                     in Nanosekunden
-    khronos_stime_nanoseconds_t vorzeichenbehaftet   Zeitspanne in Nanosekunden
-    khronos_boolean_enum_t      Aufzählungs-Boolean-Typ. Sollte nur als
-      Basistyp verwendet werden, wenn der Boolean-Typ einer Client-API ein Enum
-      ist (nicht für APIs mit Integer- oder anderem Boolean-Basistyp).
 *
- In khrplatform.h definierte Tokens:
 *
-    KHRONOS_FALSE, KHRONOS_TRUE Boolean-Enum-Werte für falsch/wahr.
 *
-    KHRONOS_SUPPORT_INT64 ist 1 bei Unterstützung von 64-Bit-Integers, sonst 0.
-    KHRONOS_SUPPORT_FLOAT ist 1 bei Unterstützung von Floats, sonst 0.
 *
- Aufrufkonventions-Makros in dieser Datei:
-    KHRONOS_APICALL
-    KHRONOS_APIENTRY
-    KHRONOS_APIATTRIBUTES
 *
- Verwendung in Funktionsprototypen:
 *
-      KHRONOS_APICALL void KHRONOS_APIENTRY funcname(
-                                  int arg1,
-                                  int arg2) KHRONOS_APIATTRIBUTES;
 */

#if defined(__SCITECH_SNAP__) && !defined(KHRONOS_STATIC)
#   define KHRONOS_STATIC 1
#endif

/*-------------------------------------------------------------------------
- Definition von KHRONOS_APICALL
 *-------------------------------------------------------------------------
- Steht im Funktionsprototyp vor dem Rückgabetyp.
 */
#if defined(KHRONOS_STATIC)
    /* Bei gesetztem KHRONOS_STATIC Header kompatibel zu statischem Linken halten. */
#   define KHRONOS_APICALL
#elif defined(_WIN32)
#   define KHRONOS_APICALL __declspec(dllimport)
#elif defined (__SYMBIAN32__)
#   define KHRONOS_APICALL IMPORT_C
#elif defined(__ANDROID__)
#   define KHRONOS_APICALL __attribute__((visibility("default")))
#else
#   define KHRONOS_APICALL
#endif

/*-------------------------------------------------------------------------
- Definition von KHRONOS_APIENTRY
 *-------------------------------------------------------------------------
- Steht nach dem Rückgabetyp und vor dem Funktionsnamen.
 */
#if defined(_WIN32) && !defined(_WIN32_WCE) && !defined(__SCITECH_SNAP__)
    /* Win32, aber nicht WinCE */
#   define KHRONOS_APIENTRY __stdcall
#else
#   define KHRONOS_APIENTRY
#endif

/*-------------------------------------------------------------------------
- Definition von KHRONOS_APIATTRIBUTES
 *-------------------------------------------------------------------------
- Steht nach der schließenden Klammer der Parameterliste.
 */
#if defined (__ARMCC_2__)
#define KHRONOS_APIATTRIBUTES __softfp
#else
#define KHRONOS_APIATTRIBUTES
#endif

/*-------------------------------------------------------------------------
- Basis-Typdefinitionen
 *-----------------------------------------------------------------------*/
#if (defined(__STDC_VERSION__) && __STDC_VERSION__ >= 199901L) || defined(__GNUC__) || defined(__SCO__) || defined(__USLC__)


/*
- Nutzt <stdint.h>
 */
#include <stdint.h>
typedef int32_t                 khronos_int32_t;
typedef uint32_t                khronos_uint32_t;
typedef int64_t                 khronos_int64_t;
typedef uint64_t                khronos_uint64_t;
#define KHRONOS_SUPPORT_INT64   1
#define KHRONOS_SUPPORT_FLOAT   1
/*
- Für Plattformen, auf denen unsigned long nicht austauschbar mit intptr_t ist
- (z. B. CHERI-erweiterte ISAs), kann stdint.h-intptr_t genutzt werden.
- Ideal wäre (u)intptr_t überall, das könnte aber zu ABI-Brüchen führen
- (anderes C++-Name-Mangling, falls khronos_uintptr_t von unsigned long auf
- unsigned long long wechselt). Daher Beschränkung auf Plattformen, bei denen
- Zeiger größer als long sind.
 */
#if defined(__SIZEOF_LONG__) && defined(__SIZEOF_POINTER__)
#if __SIZEOF_POINTER__ > __SIZEOF_LONG__
#define KHRONOS_USE_INTPTR_T
#endif
#endif

#elif defined(__VMS ) || defined(__sgi)

/*
- Nutzt <inttypes.h>
 */
#include <inttypes.h>
typedef int32_t                 khronos_int32_t;
typedef uint32_t                khronos_uint32_t;
typedef int64_t                 khronos_int64_t;
typedef uint64_t                khronos_uint64_t;
#define KHRONOS_SUPPORT_INT64   1
#define KHRONOS_SUPPORT_FLOAT   1

#elif defined(_WIN32) && !defined(__SCITECH_SNAP__)

/*
- Win32
 */
typedef __int32                 khronos_int32_t;
typedef unsigned __int32        khronos_uint32_t;
typedef __int64                 khronos_int64_t;
typedef unsigned __int64        khronos_uint64_t;
#define KHRONOS_SUPPORT_INT64   1
#define KHRONOS_SUPPORT_FLOAT   1

#elif defined(__sun__) || defined(__digital__)

/*
- Sun oder Digital
 */
typedef int                     khronos_int32_t;
typedef unsigned int            khronos_uint32_t;
#if defined(__arch64__) || defined(_LP64)
typedef long int                khronos_int64_t;
typedef unsigned long int       khronos_uint64_t;
#else
typedef long long int           khronos_int64_t;
typedef unsigned long long int  khronos_uint64_t;
#endif /* __arch64__ */
#define KHRONOS_SUPPORT_INT64   1
#define KHRONOS_SUPPORT_FLOAT   1

#elif 0

/*
- Hypothetische Plattform ohne Float- oder Int64-Unterstützung
 */
typedef int                     khronos_int32_t;
typedef unsigned int            khronos_uint32_t;
#define KHRONOS_SUPPORT_INT64   0
#define KHRONOS_SUPPORT_FLOAT   0

#else

/*
- Allgemeiner Fallback
 */
#include <stdint.h>
typedef int32_t                 khronos_int32_t;
typedef uint32_t                khronos_uint32_t;
typedef int64_t                 khronos_int64_t;
typedef uint64_t                khronos_uint64_t;
#define KHRONOS_SUPPORT_INT64   1
#define KHRONOS_SUPPORT_FLOAT   1

#endif


/*
- Auf allen Plattformen (bisher) identische Typen
 */
typedef signed   char          khronos_int8_t;
typedef unsigned char          khronos_uint8_t;
typedef signed   short int     khronos_int16_t;
typedef unsigned short int     khronos_uint16_t;

/*
- Typen, die sich zwischen LLP64 und LP64 unterscheiden – bei LLP64 sind
- Zeiger 64 Bit breit, `long` aber weiterhin 32 Bit (aktuell v. a. Win64).
 */
#ifdef KHRONOS_USE_INTPTR_T
typedef intptr_t               khronos_intptr_t;
typedef uintptr_t              khronos_uintptr_t;
#elif defined(_WIN64)
typedef signed   long long int khronos_intptr_t;
typedef unsigned long long int khronos_uintptr_t;
#else
typedef signed   long  int     khronos_intptr_t;
typedef unsigned long  int     khronos_uintptr_t;
#endif

#if defined(_WIN64)
typedef signed   long long int khronos_ssize_t;
typedef unsigned long long int khronos_usize_t;
#else
typedef signed   long  int     khronos_ssize_t;
typedef unsigned long  int     khronos_usize_t;
#endif

#if KHRONOS_SUPPORT_FLOAT
/*
- Gleitkommatyp
 */
typedef          float         khronos_float_t;
#endif

#if KHRONOS_SUPPORT_INT64
/* Zeittypen
 *
- Repräsentieren eine Zeitspanne in Nanosekunden oder eine absolute, nicht
- angepasste Systemzeit (Unadjusted System Time, Überlauf alle ~584 Jahre).
- Zeitspannen können vorzeichenbehaftet oder vorzeichenlos sein.
 */
typedef khronos_uint64_t       khronos_utime_nanoseconds_t;
typedef khronos_int64_t        khronos_stime_nanoseconds_t;
#endif

/*
- Platzhalterwert, um Enum-Typen auf 32 Bit aufzufüllen.
 */
#ifndef KHRONOS_MAX_ENUM
#define KHRONOS_MAX_ENUM 0x7FFFFFFF
#endif

/*
- Aufzählungs-Boolean-Typ
 *
- Werte ungleich Null gelten als wahr; Vergleiche sollten nicht gegen
- KHRONOS_TRUE erfolgen.
 */
typedef enum {
    KHRONOS_FALSE = 0,
    KHRONOS_TRUE  = 1,
    KHRONOS_BOOLEAN_ENUM_FORCE_SIZE = KHRONOS_MAX_ENUM
} khronos_boolean_enum_t;

#endif /* __khrplatform_h_ */
