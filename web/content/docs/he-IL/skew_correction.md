---
title: "תיקון סטייה מניצבות"
---

# תיקון סטייה מניצבות {#skew-correction}

גרסת Klipper של U1 כוללת את המודול `skew_correction` של Klipper ‏(`klippy/extras/skew_correction.py` ב־[Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)). בקושחה המורחבת אפשר להפעיל אותו מ־`extended/klipper/` ולטעון אותו בתחילת כל הדפסה באמצעות [טריגר להדפסה](klipper_hooks.md).

## מדידה {#measure}

צרו את `extended/klipper/skew_correction.cfg` עם השורה הבאה בלבד והפעילו מחדש את Klipper:

```cfg
[skew_correction]
```

פעולה זו טוענת את המודול בלי להחיל תיקון ומוסיפה את פקודות תיקון הסטייה. הדפיסו ריבוע לכיול סטייה ומדדו בקליבר את האלכסונים `AC` ו־`BD` ואת הצלע `AD`, כמתואר ב[מדריך לתיקון סטייה של Klipper](https://www.klipper3d.org/Skew_Correction.html). אחר כך הריצו את הפקודה הבאה במסוף והזינו את הערכים שלכם במ״מ:

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

הפקודה מציגה את הסטייה ברדיאנים ובמעלות ואינה משנה דבר.

## הגדרה {#configure}

הוסיפו לאותו קובץ פרופיל עם הערך ברדיאנים ב־`xy_skew` ואת הטריגרים:

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

הפעילו מחדש את Klipper. התיקון פעיל מסיום `PRINT_START` ועד תחילת `PRINT_END` או `CANCEL_PRINT`. הריצו את `GET_CURRENT_SKEW` במהלך הדפסה כדי לבדוק זאת.

## הערות {#notes}

- השתמשו ב־`SKEW_PROFILE LOAD` בטריגר, ולא ב־`SET_SKEW XY=...`. במודול של U1, ‏`SET_SKEW XY=...` אינו מאפס את המיקום של `gcode_move`. לכן התנועה הבאה שאינה מציינת גם את `X` וגם את `Y` עלולה להסיט את ראש ההדפסה בציר X. ‏`SKEW_PROFILE LOAD` ו־`SET_SKEW CLEAR=1` כן מאפסים את המיקום
- החלפות כלים ב־`extruder.py` מזיזות את ראש ההדפסה באמצעות `toolhead.manual_move`, שעוקף את ההתמרות של `gcode_move`, כך שהתיקון אינו חל על התנועות האלה
- במקרה של שגיאת הדפסה, `[virtual_sdcard]` מריץ את `CANCEL_PRINT` ‏(`on_error_gcode` ב־`fluidd.cfg`), וטריגר הביטול מסיר את התיקון. השהיית הדפסה משאירה אותו פעיל
- כדי למדוד שוב, הסירו את המאקרו `_PRINT_START_SKEW`, הפעילו מחדש את Klipper והדפיסו את הריבוע

## ראו גם {#see-also}

- [קובצי תצורה מותאמים אישית ל־Klipper ול־Moonraker](klipper_includes.md)
- [טריגרים לאירועי הדפסה ב־Klipper](klipper_hooks.md)
