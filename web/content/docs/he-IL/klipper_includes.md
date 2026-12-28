---
title: "קובצי תצורה מותאמים אישית ל־Klipper ול־Moonraker"
---

# קובצי תצורה מותאמים אישית ל־Klipper ול־Moonraker {#klipper-and-moonraker-custom-includes}


הוסיפו קובצי תצורה מותאמים אישית ל־Klipper ול־Moonraker דרך ממשק האינטרנט של Fluidd או Mainsail.

קובצי התצורה נכללים בתצורה אוטומטית מהמיקומים הבאים:
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## שימוש {#usage}

1. פתחו את Fluidd או את Mainsail ‏(`http://<printer-ip>`)
2. עברו לכרטיסייה **Configuration**
3. נווטו לתיקייה **extended/klipper/** או **extended/moonraker/**
4. צרו קובצי `.cfg` עם התצורה המותאמת שלכם
5. הפעילו מחדש את השירות המתאים לאחר ביצוע שינויים

### דוגמה לפקודת מאקרו מותאמת ב־Klipper {#example-custom-klipper-macro}

צרו את `extended/klipper/custom-macros.cfg`:

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

לדוגמאות להגדרת מצלמות, ראו [תמיכה במצלמות](camera_support.md#configuration).

## הערות חשובות {#important-notes}

- כל קובצי `.cfg` ב־`extended/klipper/` וב־`extended/moonraker/` נכללים אוטומטית
- קובצי תצורה נשמרים לאחר אתחול
- אל תשנו ואל תסירו את קובצי מציין המקום `00_keep.cfg`
- תצורה לא תקינה תמנע מ־Klipper או מ־Moonraker לעלות
- בדקו שינויים בזהירות לפני הדפסה

## שחזור תצורה {#configuration-recovery}

אם תצורה לא תקינה משביתה את Moonraker (המדפסת לא מתחברת ל־Wi-Fi), ראו הוראות שחזור ב[הגדרות קושחה – שחזור ואיפוס](firmware_config.md#recovery--reset).

## ראו גם {#see-also}

- [טריגרים לאירועי הדפסה ב־Klipper](klipper_hooks.md) – תגובה לאירועי `PRINT_START`, `PRINT_END` ו־`CANCEL_PRINT` מתוך קובצי התצורה המותאמים
