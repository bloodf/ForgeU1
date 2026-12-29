---
title: "תמיכה במצלמות"
---

# תמיכה במצלמות {#camera-support}


‏ForgeU1 כוללת תמיכה במצלמות עם האצת חומרה ושידור WebRTC.

## תכונות {#features}

- מערך מצלמות עם האצת חומרה (Rockchip MPP/VPU) ושידור WebRTC
- תמיכה במצלמה פנימית בחיבור MIPI CSI ובמצלמות USB
- שידור WebRTC בהשהיה נמוכה (האיכות והביצועים הטובים ביותר)
- זיהוי חיבור וניתוק של מצלמות USB תוך כדי פעולה
- תצורות רזולוציה וקצב פריימים לבחירה (שירות `v4l2-mpp` בלבד)
- פקדי מצלמה בדפדפן עם שמירת הגדרות
- תמיכה אופציונלית בשידור RTSP
- תאימות לזיהוי באמצעות AI ולתכונות Snapmaker Cloud

## גישה למצלמות {#accessing-cameras}

### מצלמה פנימית {#internal-camera}

כתובת הגישה: `http://<printer-ip>/webcam/`

המצלמה הפנימית מוגדרת ומופעלת אוטומטית.

### מצלמת USB {#usb-camera}

כתובת הגישה: `http://<printer-ip>/webcam2/`

יש להפעיל תחילה מצלמות USB. להוראות, ראו [הגדרת מצלמת USB](#usb-camera-configuration) בהמשך.

## פקדי מצלמה {#camera-controls}

**הערה: פקדי המצלמה ושידור RTSP זמינים רק בשירות המצלמה בהאצת חומרה (`v4l2-mpp`).**

שירות המצלמה `v4l2-mpp` כולל ממשק אינטרנט לשינוי הגדרות המצלמה בזמן אמת. הפקדים הזמינים תלויים ביכולות החומרה של המצלמה.

### גישה לפקדי מצלמה {#accessing-camera-controls}

פקדי המצלמה זמינים בכתובות הבאות:
- מצלמה פנימית: `http://<printer-ip>/webcam/control`
- מצלמת USB: ‏`http://<printer-ip>/webcam2/control`

כשהמצלמה המתאימה מוגדרת ל־**האצת חומרה (`v4l2-mpp`)** ‏(`paxx12` ב־`extended2.cfg`), בהגדרות קושחה מוצגים גם הקישורים המהירים **פקדי מצלמה פנימית** ו**פקדי מצלמת USB** לצד קישורים לשידורי המצלמות.

כדי להפעיל מחדש את שירותי השידור הפעילים של `v4l2-mpp` (`S99v4l2-mpp-mipi` ו־`S99v4l2-mpp-usb`) בלי לאתחל, הריצו את **הפעלה מחדש של שידורי המצלמות** תחת **פעולות ← שירותים** בהגדרות קושחה.

### שמירת הגדרות {#settings-persistence}

הגדרות המצלמה נשמרות אוטומטית גם לאחר אתחול:
- מצלמה פנימית: `/oem/printer_data/config/extended/camera/case.json`
- מצלמת USB: ‏`/oem/printer_data/config/extended/camera/usb.json`

כדי לאפס את הגדרות המצלמה לברירת המחדל, מחקו את קובץ ה־JSON המתאים ואתחלו את המדפסת.

## תצורה {#configuration}

### בחירת מצלמה פנימית {#internal-camera-selection}

כברירת מחדל, ForgeU1 משתמשת בשירות מצלמה מותאם עם האצת חומרה (`paxx12` / ‏`v4l2-mpp`).

#### שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור המצלמה ובחרו בשירות הרצוי למצלמה הפנימית, או השביתו אותה. אי אפשר לשנות את מנהל ההתקן של המצלמה או את מצב השידור בזמן הדפסה:
- **האצת חומרה (`v4l2-mpp`)** ‏(ערך INI ‏`paxx12` לצורכי תאימות) עוצר את `S90lmd`, מפעיל מחדש את `S99v4l2-mpp-mipi`, מפעיל שוב את `S90lmd` כדי ש־`20-camera-selection.sh` יטען מראש את `libv4l2-imposter.so` וישאיר את מסך המגע פעיל, ומפעיל מחדש את Moonraker.
- **Snapmaker** ‏(`snapmaker`) עוצר את `S99v4l2-mpp-mipi`, מפעיל מחדש את `S90lmd` בנתיב המצלמה המקורי ומפעיל מחדש את Moonraker כדי ש־`/etc/hooks/moonraker.d/14-internal-camera.sh` ימחק את `[webcam case]` מ־`02_internal_camera.cfg`, בלי להשאיר רשומת מצלמה שנתקעת בניסיון התחברות.
- **מושבת** ‏(`none`) מבקש אישור, כותב את `[camera] internal: none` ל־`extended2.cfg`, מנקה את `[webcam case]` מ־`02_internal_camera.cfg` ועוצר את `S99v4l2-mpp-mipi` ואת `S90lmd`. עצירת `lmd` מכבה את מסך המגע (כולל HelixScreen) ואת זיהוי פגמי ההדפסה באמצעות AI, גם לאחר אתחול, עד להפעלה מחדש של המצלמה הפנימית.

כאשר `camera-internal` מוגדר ל־`paxx12` או ל־`paxx12-ai`, באזור המצלמה מופיעה גם ההגדרה **מצב שידור מצלמה פנימית** ‏(`camera-internal-stream-mode`), עם האפשרויות `WebRTC` (ברירת מחדל), ‏`H.264` ו־`MJPEG`. שינוי ההגדרה שומר את `[camera] internal_stream_mode` ב־`extended2.cfg` ומפעיל מחדש את Moonraker, כדי ש־`/etc/hooks/moonraker.d/14-internal-camera.sh` יעדכן את רשומת `[webcam case]` היחידה ב־`/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` במקומה בלי ליצור מצלמות כפולות.

#### הגדרה ידנית (מתקדם) {#manual-setup-advanced}

**שלב 1:** ערכו את `/home/lava/printer_data/config/extended/extended2.cfg`.

כדי לעבור לשירות המצלמה המקורי של Snapmaker:
```ini
[camera]
internal: snapmaker
```

כדי להשבית לגמרי את המצלמה הפנימית (פעולה זו משביתה גם סרטוני הילוך מהיר):
```ini
[camera]
internal: none
```

**שלב 2:** (אופציונלי) הגדירו את `internal_stream_mode` תחת `[camera]` בקובץ `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_stream_mode: webrtc
```

טריגר Moonraker ‏`/etc/hooks/moonraker.d/14-internal-camera.sh` יוצר מחדש את `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` בהפעלת Moonraker עם מקטע `[webcam case]` אחד. קובץ קיים שאין בו `# Managed by ` מגובה פעם אחת ל־`02_internal_camera.cfg.bak`.

**מצבי שידור זמינים:**
- `webrtc` – שידור WebRTC ‏(`webrtc-camerastreamer`, ‏`/webcam/webrtc`, ברירת מחדל)
- `h264` – שידור H264/MJPEG בתוך iframe ‏(`iframe`, ‏`/webcam/player`)
- `mjpeg` – שידור MJPEG ‏(`mjpegstreamer-adaptive`, ‏`/webcam/stream.mjpg`)

**שלב 3:** אתחלו את המדפסת כדי להחיל את השינויים.

הערה: במצלמה הפנימית יכולים לפעול בכל רגע שירות מצלמה אחד ומצב שידור אחד בלבד.

### הגדרת מצלמת USB {#usb-camera-configuration}

התמיכה במצלמת USB מושבתת כברירת מחדל (שירות `v4l2-mpp` בלבד).

#### שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred-1}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור המצלמה והפעילו תמיכה במצלמת USB. פעולה זו תגדיר אוטומטית את שירות המצלמה ואת הגדרות השידור של Moonraker.

#### הגדרה ידנית (מתקדם) {#manual-setup-advanced-1}

**שלב 1:** ערכו את `/home/lava/printer_data/config/extended/extended2.cfg` כדי להפעיל את מצלמת ה־USB:
```ini
[camera]
usb: paxx12
```

**שלב 2:** (אופציונלי) הגדירו את `usb_stream_mode` תחת `[camera]` בקובץ `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
usb_stream_mode: webrtc
```

טריגר Moonraker ‏`/etc/hooks/moonraker.d/15-usb-camera.sh` יוצר מחדש את `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` בהפעלת Moonraker עם מקטע `[webcam usb]` אחד. קובץ קיים שאין בו `# Managed by ` מגובה פעם אחת ל־`03_usb_camera.cfg.bak`.

**מצבי שידור זמינים:**
- `webrtc` – שידור WebRTC ‏(`webrtc-camerastreamer`, ‏`/webcam2/webrtc`, ברירת מחדל)
- `h264` – שידור H264/MJPEG בתוך iframe ‏(`iframe`, ‏`/webcam2/player`)
- `mjpeg` – שידור MJPEG ‏(`mjpegstreamer-adaptive`, ‏`/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="הגדרות מצלמת USB ב־Fluidd" width="300"/>

**שלב 3:** אתחלו את המדפסת כדי להחיל את השינויים.

להשבתת מצלמת ה־USB, הגדירו את `usb: none` ב־extended2.cfg.

כשהן מופעלות, מצלמות USB נגישות ב־`http://<printer-ip>/webcam2/`. ‏`03_usb_camera.cfg` של Moonraker מסונכרן אוטומטית על ידי `/etc/hooks/moonraker.d/15-usb-camera.sh` מתוך `[camera] usb` ו־`[camera] usb_stream_mode` ‏(`webrtc`, ‏`h264`, ‏`mjpeg`), תוך שימוש חוזר במקטע `[webcam usb]` היחיד. כאשר `[camera] usb_stream_mode` אינו מוגדר, הטריגר מעביר רשומות `h264` או `mjpeg` ישנות מ־`03_usb_camera.cfg` ושומר אותן ב־`extended2.cfg`.

ממשקי JSON לבקרת מצלמות זמינים ב־`/webcam/api/controls` (פנימית) וב־`/webcam2/api/controls` (‏USB), ומופעלים באמצעות `/server/camera_controls/*` (ראו [ממשקי API וחוזים של U1 המורחבת](u1_apis.md)).

הערה: רק מצב שידור אחד יכול להיות פעיל בכל מצלמה.

### רזולוציה וקצב פריימים {#resolution--framerate}

זמין רק בשירות המצלמה בהאצת חומרה (`v4l2-mpp`).

רזולוציית המצלמה הפנימית קבועה על 1080p (נדרש לזיהוי באמצעות AI). אפשר להפחית רק את קצב הפריימים. במצלמת USB אפשר להפחית גם את הרזולוציה וגם את קצב הפריימים כדי לצמצם את השימוש ברוחב הפס ובמעבד.

#### שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred-2}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור המצלמה ובחרו **רזולוציית מצלמה פנימית** או **רזולוציית מצלמת USB**, או את שתיהן. **רזולוציית מצלמה פנימית** מופיעה כשהמצלמה הפנימית מוגדרת ל־`paxx12` או ל־`paxx12-ai`. **רזולוציית מצלמת USB** מופיעה כשמצלמת ה־USB מוגדרת ל־`paxx12`.

#### הגדרה ידנית (מתקדם) {#manual-setup-advanced-2}

**שלב 1:** ערכו את `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

אפשרויות למצלמה פנימית: `1080p30`, ‏`1080p25` (ברירת מחדל), ‏`1080p15`, ‏`1080p5`.

אפשרויות למצלמת USB: ‏`1080p30`, ‏`1080p25` (ברירת מחדל), ‏`1080p5`, ‏`720p30`, ‏`720p25`, ‏`720p5`, ‏`360p30`, ‏`360p25`, ‏`360p5`.

**שלב 2:** הפעילו מחדש את שירות המצלמה המתאים (`S99v4l2-mpp-mipi` או `S99v4l2-mpp-usb`) או אתחלו את המדפסת כדי להחיל את השינויים.

### חשיפה של המצלמה הפנימית {#internal-camera-exposure}

חשיפה ידנית דורשת תמונת בסיס של ForgeU1 בגרסה `1.1.0`. המצלמה הפנימית `paxx12` משתמשת בחשיפה אוטומטית כברירת מחדל. בחרו **חשיפה של המצלמה הפנימית** בהגדרות קושחה כדי לשמור את `exposure` ואת `analogue_gain` מפקדי המצלמה, או הגדירו את `internal_exposure: manual` תחת `[camera]` בקובץ `extended2.cfg`. אתחלו כדי להחיל את ההגדרה. חשיפה ידנית משנה גם את התמונה המשמשת לזיהוי באמצעות AI ולסרטוני הילוך מהיר. התאימו את החשיפה לתנאי התאורה.

ההגדרה אינה חלה על `snapmaker` או על `paxx12-ai`. כאשר `manual` נבחרת, שינוי מצב המצלמה הפנימית בהגדרות קושחה מאתחל את המדפסת כדי להחיל את הכוונון המתאים. אם אתם משנים את המצב בעריכת קובץ התצורה, אתחלו את המדפסת לאחר מכן.

### שידור RTSP {#rtsp-streaming}

שידור RTSP מושבת כברירת מחדל (שירות `v4l2-mpp` בלבד).

בגרסת Base `1.1.0` לכל לקוח RTSP יש תור נפרד. כשהתור מתמלא, הלקוח ממשיך מפריים המפתח הבא של H.264‏ (IDR) שכולל SPS ו־PPS. השידור ב־HTTP לא השתנה.

#### שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred-3}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור המצלמה והפעילו שידור RTSP.

#### הגדרה ידנית (מתקדם) {#manual-setup-advanced-3}

**שלב 1:** ערכו את `/home/lava/printer_data/config/extended/extended2.cfg` כדי להפעיל RTSP:
```ini
[camera]
rtsp: true
```

**שלב 2:** אתחלו את המדפסת כדי להחיל את השינויים.

שידורי RTSP יהיו זמינים בכתובות:
- מצלמה פנימית: `rtsp://<printer-ip>:8554/stream`
- מצלמת USB: ‏`rtsp://<printer-ip>:8555/stream`

### התאמות מצלמה ב־Fluidd {#fluidd-camera-mods}

תוספות אופציונליות לתצוגות המצלמה של Fluidd, כבויות כברירת מחדל:
- **הגדלה** – גללו כדי להגדיל את תמונת המצלמה עד פי 8, גררו כדי לזוז בתמונה ולחצו פעמיים כדי לאפס
- **הגדלה ותצוגת מצב** – הגדלה ולוח מצב מעל תמונת המצלמה: מצב ההדפסה, קובץ, התקדמות, זמן נותר ושעת סיום משוערת (שקלול של הערכת תוכנת החיתוך וההתקדמות), טמפרטורות הדיזה, המשטח והתא, הכלים וצבעי הפילמנט שלהם עם סימון הכלי הפעיל, מתג תאורה, קצב פריימים וכפתור עצירה

התוספות זמינות רק ב־Fluidd. ממשק Mainsail נשאר כפי שהיה.

#### שימוש בממשק האינטרנט של הגדרות קושחה (מומלץ) {#using-firmware-config-web-ui-preferred-4}

פתחו את [ממשק הגדרות קושחה](firmware_config.md), עברו לאזור ממשק האינטרנט ובחרו **תוספות מצלמה ב־Fluidd**. טענו מחדש את Fluidd ‏(Ctrl+F5) להחלת השינויים.

#### הגדרה ידנית (מתקדם) {#manual-setup-advanced-4}

ערכו את `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[web]
camera_mods: overlay
```

אפשרויות: ‏`off` (ברירת מחדל), ‏`zoom`, ‏`overlay`. טענו מחדש את Fluidd להחלת השינויים.

### רישום ביומן מצלמה {#camera-logging}

**שלב 1:** ערכו את `/home/lava/printer_data/config/extended/extended2.cfg` כדי להפעיל רישום ביומן:
```ini
[camera]
logs: syslog
```

**שלב 2:** אתחלו את המדפסת כדי להחיל את השינויים.

היומנים זמינים ב־`/var/log/messages`.

## תמיכה בסרטוני הילוך מהיר {#timelapse-support}

הפעילו צילום בהילוך מהיר בהעדפות ההדפסה של Snapmaker. הקושחה המקורית מקליטה במצלמה הפנימית. שידור חי ממצלמת USB אינו מחליף אותה. אם מופיע מסך שחור ב־Fluidd, בדקו בנפרד את השידור החי בכתובת `/webcam/`.

רכיב התאימות של Moonraker מציג את תיקיית המצלמה בשם `timelapse` ב־Fluidd וב־Mainsail. הוא תמיד מחזיר `enabled: false` ואינו שומר הגדרות. בדקו את ה־G-code של תוכנת החיתוך לפי [הגדרות ההדפסה](tweaks.md).

אם קובץ MP4 אינו מתנגן, נסו להריץ את הפקודה `fix_timelapse broken.mp4 recovered.mp4` דרך SSH. אפשר לשחזר רק תמונות שכבר צולמו.
