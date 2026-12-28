---
title: "ניטור"
---

# ניטור {#monitoring}


חשפו מדדים של המדפסת לשילוב עם מערכות ניטור כמו Grafana, ‏Home Assistant או DataDog. עקבו אחר התקדמות ההדפסה, טמפרטורות ונתוני תפעול.

## תכונות זמינות {#available-features}

### מדדים מובנים בממשק Moonraker API {#moonraker-api-built-in-metrics}

מופעל תמיד בכל מדפסת שמריצה את Moonraker. זוהי תכונת בסיס שיישומי לקוח דורשים:
- ‏Fluidd, ‏Mainsail
- ‏Orca, ‏Snapmaker Orca
- ‏Mobileraker, ‏Octoapp, ‏OctoPrint, ‏AllMyPrinters
- שילוב Moonraker ב־Home Assistant

אפשר להגדיר איסוף מדדים משלכם בעזרת Moonraker API.

### מייצא מדדים של Klipper {#klipper-metrics-exporter}

חושף [מדדי Klipper](https://github.com/scross01/prometheus-klipper-exporter) דרך נקודת קצה ב־HTTP למערכות [OpenMetrics/Prometheus](https://github.com/prometheus/OpenMetrics). הרכיב `prometheus-klipper-exporter` הכלול (`v0.18.0`) כולל את המודול האופציונלי `snapmaker_purifier` למדדי המכסה העליון של Snapmaker U1 (אובייקט Klipper ‏`purifier`).

מושבת כברירת מחדל.

#### שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור ניטור והפעילו את מייצא המדדים של Klipper.

#### הגדרה ידנית (מתקדם) {#manual-setup-advanced}

**שלב 1:** ערכו את `/home/lava/printer_data/config/extended/extended2.cfg` כדי להפעיל את המייצא:
```ini
[monitoring]
klipper_exporter: :9101
```

**שלב 2:** אתחלו את המדפסת כדי להחיל את השינויים.

## איסוף מדדים עם Home Assistant {#collecting-metrics-with-home-assistant}

**הגדרה:**
1. התקינו את [Home Assistant Community Store ‏(HACS)](https://www.hacs.xyz/docs/use/)
2. התקינו את [שילוב Moonraker](https://github.com/marcolivierarsenault/moonraker-home-assistant) דרך HACS
   - [הוראות התקנה](https://moonraker-home-assistant.readthedocs.io/en/latest/install.html)
3. הוסיפו את שילוב Moonraker והתחברו ל־Snapmaker U1 שלכם

לאחר ההגדרה אפשר להציג מדדים ב־Home Assistant או להעביר אותם למערכות אחרות, כמו [DataDog](https://github.com/kamaradclimber/datadog-integration-ha).

## ניטור עם AllMyPrinters {#monitoring-with-allmyprinters}

‏[AllMyPrinters](https://allmyprinters.com) היא אפליקציה ל־Android, ל־iOS ולדפדפן, עם סוכן אופציונלי באירוח עצמי (Docker, תוסף Home Assistant, ‏Windows, ‏macOS). היא מתחברת ל־U1 דרך Moonraker API ומציגה את התקדמות ההדפסה, טמפרטורות, את המצלמה ואת הסלילים בכל ראש הדפסה.

עם ForgeU1 היא משתמשת גם בנתונים הבאים:
- [מערך המצלמות](camera_support.md), כולל מעבר למצלמת USB
- סלילים ב־[Spoolman](spoolman.md), כולל תגיות המאוחסנות ב־`card_uids`
- [המסך המרוחק](remote_screen.md), שמאפשר לצפות בתצוגת ה־U1 ולגעת בה (דרך הסוכן בלבד)

השימוש באפליקציה ובסוכן חינמי. חלק מתכונות הסוכן דורשות מנוי בתשלום.

## איסוף מדדים באמצעות OpenMetrics או Prometheus {#collecting-metrics-with-openmetricsprometheus}

### Prometheus ו־Grafana {#prometheus-and-grafana}

לאחר ההפעלה, prometheus-klipper-exporter כבר פועל במדפסת. הוראות הגדרה: https://github.com/scross01/prometheus-klipper-exporter/tree/main/example

הגדירו ב־Prometheus את כתובת ה־IP ואת היציאה של המדפסת. אין צורך להגדיר Docker במדפסת.

המדדים האלה דורשים את Base `1.1.0`. יש להגביל את הגישה ליצואן המדדים לרשת מהימנה. החליפו את `<printer>` בשם המדפסת ברשת. כדי לדלג על המזינים, הסירו את `&modules=snapmaker_filament_feed`.

```text
http://<printer>:9101/probe?target=127.0.0.1:7125&modules=printer_objects&modules=snapmaker_filament_feed
```

`klipper_extruder_temperature` עדיין מציג את הטמפרטורה של T0. המדד `klipper_extruders_temperature` מכסה את T0 עד T3. המדד `klipper_toolhead_active_extruder_info` מזהה את הכלי הפעיל. הערך `0` במדד `filament_detected` מציין ערוץ ריק, גם אם `filament_info` עדיין מכיל את נתוני הסליל האחרון.

```promql
klipper_extruders_temperature{extruder="extruder3"}
klipper_toolhead_active_extruder_info
klipper_snapmaker_filament_feed_filament_detected{channel="2"}
```

### סוכן DataDog {#datadog-agent}

השתמשו ב[שילוב OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/) של DataDog כדי לאסוף מדדי Prometheus.

**הגדרה:**
1. צרו את `/etc/datadog-agent/conf.d/openmetrics.d/snapmaker_u1.yaml` במחשב שמפעיל את סוכן DataDog
   - הגדרה לדוגמה: [overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml](../overlays/firmware-extended/67-app-monitoring/examples/example_datadog_snapmaker_u1.yaml)
2. ערכו את ההגדרות והזינו את כתובת ה־IP של המדפסת
3. הפעילו מחדש את סוכן DataDog

**לוח מחוונים לדוגמה:** https://p.datadoghq.com/sb/750c84c6f-0e38a89ca620e6047171edbfb15b756e
