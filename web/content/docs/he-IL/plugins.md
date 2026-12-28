---
title: "תוספים וכלים נלווים"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# תוספים וכלים נלווים {#companion-plugins-and-tools}

תוספים וכלי חומרה אלה בקוד פתוח מיועדים לשימוש עם **ForgeU1** ו־Snapmaker U1.

## תוספי OrcaSlicer {#orcaslicer-plugins}

| פרויקט | מטרה | שילוב עם ForgeU1 |
| --- | --- | --- |
| [U1 Control ‏(`u1control`)](https://github.com/bloodf/u1control) | תוסף ל־OrcaSlicer 2.5 ומעלה להכנת הדפסה, עם מיפוי ראשי הדפסה, שידורי מצלמה חיים, פרופילי פילמנט מ־RFID, סנכרון Spoolman, מנהל קבצים והגדרות קושחה | קורא את `GET /firmware-config/api/capabilities` ומשתמש ב[ממשקי API של Wave 7](u1_apis.md) (אימות עם `X-Api-Key`, ‏Bearer, עוגייה או `?token=`) |
| [Spooler](https://github.com/bloodf/spooler) | מלאי Spoolman עבור OrcaSlicer, עם סנכרון אוטומטי של פרופילי פילמנט ומצב חריצי המדפסת בזמן אמת | פועל לצד [SpoolLink](spoolman.md) כדי שההגדרות המוכנות בתוכנת החיתוך יתאימו לסלילים הטעונים |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | מחשב את מחיר ההדפסה לכל משטח לפי עלות פילמנט מ־Spoolman, אנרגיה, עבודה, עמלות, תמחור אצוות והצעות מחיר | קורא נתוני עלות פילמנט מאותו מופע של Spoolman שבו ForgeU1 משתמש |
| [Embedder](https://github.com/bloodf/embedder) | יוצר שקעים למגנטים ולתגי NFC עם השהיות הדפסה אוטומטיות ב־OrcaSlicer 2.5 ומעלה | עובד עם `PAUSE`/`RESUME` של Klipper ועם השהיה בטוחה בהדפסה לפי עצם ב־ForgeU1 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | מסדר עצמים על משטחי הדפסה לפי הגאומטריה בפועל של החלקים כדי שצורות קעורות ישתלבו זו בזו | כלי סידור שפועל כולו בתוכנת החיתוך ותואם לעבודות ההדפסה של ForgeU1 |

## חומרה וכלים נלווים למחשב {#companion-hardware-and-desktop-tools}

| פרויקט | מטרה | שילוב עם ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | משקל פילמנט בקוד פתוח המבוסס על ESP32-S3, עם NFC, ממשק מלאי מקומי בדפדפן, שילוב אופציונלי של Spoolman וקובצי CAD להדפסה | עוקב אחר משקל הפילמנט שנותר בסלילים ואחר תגים לצד [OpenRFID](design/rfid.md#enabling-openrfid) ו־[Spoolman](spoolman.md) ב־ForgeU1 |
| [PeekForge](https://github.com/bloodf/peekforge) | הרחבה ל־Quick Look ב־macOS לקובצי הדפסה בתלת־ממד ו־CAD ‏(STL, ‏3MF רב־צבעי, STEP, ‏IGES, ‏GLB, ‏OBJ) ו־Markdown | מציג תצוגה מקדימה מקומית ב־macOS של משטחי U1 שיוצאו ושל מדריכי המאגר |

## שימוש ב־U1 Control עם ForgeU1 {#using-u1-control-with-forgeu1}

1. התקינו את [U1 Control](https://github.com/bloodf/u1control) ב־OrcaSlicer 2.5 ומעלה.
2. הגדירו בו את כתובת המדפסת (`http://<printer-ip>`).
3. אם **דרישת התחברות** (`force_logins: true`) מופעלת ב[הגדרות הקושחה](firmware_config.md), ספקו את מפתח ה־API של Moonraker ‏(`X-Api-Key`) או התחברו כך שבדיקות האימות של nginx יצליחו ב־`/firmware-config/`, ב־`/screen/` וב־`/webcam*/`.
4. `u1control` קורא ל־`GET /firmware-config/api/capabilities` כדי לזהות את `brand: "ForgeU1"`, גרסת השכבה הפעילה, המצלמות, ממשק המסך, מצב צפייה בלבד ונקודות הקצה הזמינות.

לתיעוד מלא של נקודות הקצה ראו [ממשקי API וחוזים של ForgeU1](u1_apis.md).
