---
title: "푸시 알림"
---

# 푸시 알림 {#push-notifications}

출력, 진행률, 오류, 필라멘트 알림을 카메라 사진과 함께 ntfy, Pushover, Gotify, Telegram, Discord, 이메일 또는 웹훅으로 보낼 수 있습니다. 각 알림의 문구와 사진을 편집하고 알림을 추가할 수 있습니다.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="프린터가 주차하기 전에 촬영한 이미지가 포함된 ntfy 앱의 출력 완료 알림">

*출력 완료 알림*

[pushraker](https://github.com/noon92/pushraker)는 펌웨어에 포함되어 있지만 설정하기 전에는 알림을 보내지 않습니다. [펌웨어 설정](firmware_config.md)(`http://<printer>/notifications/`) 상단의 링크 목록에서 **푸시 알림**을 여세요.

<img src="screenshots/pushraker-editor.png" alt="출력 시작 알림 편집기. 제목, 내용, 사용할 수 있는 값, 이미지, 미리보기를 표시합니다.">

*알림 템플릿 편집기*

<img src="screenshots/pushraker-email.png" width="600" alt="필라멘트 부족 이메일 알림. 스풀과 프린터가 스풀을 사용할 순서를 표시합니다.">

*필라멘트 부족 이메일 알림*

## 알려진 문제 {#known-issues}

1. 오류(`pushraker` 0.4.7 이하): 알림을 이메일로만 보내도록 설정하면 설정 화면에서 저장할 수 없습니다.\
   해결 방법: `Push`에서 푸시 알림을 켜고 `https://example.invalid` 같은 가상의 `ntfy` 서버를 추가하거나 `Use public server`를 누르세요. 그런 다음 푸시 알림을 끄고 저장하세요. ntfy로는 알림이 전송되지 않습니다(로그에서 확인).

## pushraker 문서 {#pushraker-documentation}

- [설정](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [서비스 선택](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [알림 편집](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [사용자 지정 알림](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [문제 해결](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [전체 안내서](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

질문이나 제안은 Snapmaker Discord의 [pushraker 채널](https://discord.com/channels/1086575708903571536/1561488591228510308)에 남겨 주세요.
