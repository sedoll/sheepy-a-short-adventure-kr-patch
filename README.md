<p align="right">
  <b>한국어</b> | <a href="README.en.md">English</a>
</p>

# Sheepy: A Short Adventure 비공식 한국어 패치

Steam 무료 인디 플랫포머 게임 **Sheepy: A Short Adventure**의 비공식 한국어 패치입니다.  
게임의 픽셀 아트 감성을 해치지 않도록 **둥근모꼴+(DungGeunMo, Public Domain)** 폰트로 전체 15개 SpriteFont 비트맵 아틀라스를 새로 제작해 적용했습니다.

![타이틀 화면](screenshots/01_title.jpg)

---

## 주요 특징

- **전체 텍스트 100% 한국어 번역 (총 188개 항목)**
  - 메인 메뉴, 일시정지, 설정, 경고문 및 조작 안내 UI
  - 챕터 타이틀 및 보스 이름·이명
  - 구역별 쪽지(노트) 21종 전체
  - 게임 내 음성 기록(라디오/엘리베이터/탐정 등) 자막 전체
  - 엔딩 크레딧
- **둥근모꼴(DungGeunMo) 픽셀 폰트 & 원본 발광 스타일 재현**
  - UI·쪽지(화이트 글로우), 챕터·보스·크레딧(시안 글로우), 자막(블랙 그림자) 등 원본 SpriteFont의 비주얼 스타일을 그대로 유지했습니다.
  - 게임패드/키보드 아이콘(`Ⓨ`, `ⓧ`, `Ⓔ`, `♡`)을 원본 그대로 보존했습니다.
- **언어 선택 화면 태극기 지원**
  - 첫 실행 언어 선택 화면에서 첫 번째 언어(기존 English 슬롯)가 **태극기 + 한국어**로 표시됩니다.
- **별도 프로그램 설치 없는 원클릭 설치**
  - Python 등 외부 런타임 없이 Windows 기본 PowerShell만으로 동작하며, 원본 게임 파일은 자동으로 `package.nw.bak`으로 백업됩니다.
  - 저작권 보호를 위해 게임 원본 리소스는 포함하지 않으며, 사용자의 로컬 `package.nw`에 패치 데이터만 안전하게 적용합니다.

---

## 적용 스크린샷

| 타이틀 화면 | 보스전 연출 |
| :---: | :---: |
| ![타이틀 화면](screenshots/01_title.jpg) | ![보스전 연출](screenshots/02_boss.jpg) |

| 음성 기록 자막 | 구역별 쪽지 (노트) |
| :---: | :---: |
| ![음성 기록 자막](screenshots/03_subtitles.jpg) | ![구역별 쪽지](screenshots/04_notes.jpg) |

---

## 설치 방법 (Windows / Steam)

1. 우측 상단 **[Code] → [Download ZIP]** 또는 **[Releases]**에서 패치 압축 파일을 다운로드한 뒤 압축을 해제합니다.
2. 압축을 푼 폴더에서 **`install_patch.bat`** 파일을 더블클릭해 실행합니다.
   - Steam 기본 설치 경로(`C:\Program Files (x86)\Steam\steamapps\common\Sheepy A Short Adventure` 등)를 자동으로 탐색합니다.
   - 자동 탐색이 되지 않으면 게임 설치 폴더 경로를 직접 입력하거나, 압축 푼 파일들을 게임 설치 폴더에 넣고 실행해 주세요.
3. 설치 완료 메시지가 뜨면 게임을 실행하고, 언어 선택 화면에서 **태극기(한국어)**를 선택합니다.

> **참고**: Windows SmartScreen 경고가 뜨는 경우 `추가 정보` → `실행`을 눌러 진행할 수 있습니다. 모든 설치 스크립트([patch_installer.ps1](patch_installer.ps1))는 텍스트로 공개되어 있습니다.

---

## 원본 복구 (제거) 방법

- **`uninstall_patch.bat`** 파일을 더블클릭하면 자동 백업된 `package.nw.bak`으로 즉시 복구됩니다.
- 또는 Steam 라이브러리에서 게임 우클릭 → **속성 → 설치된 파일 → 게임 파일 무결성 검사**로도 원본 복구가 가능합니다.

---

## 기술적 참고사항

- **게임 엔진**: Construct 3 / NW.js (`package.nw`)
- **적용 방식**:
  - `languages.json`의 1번 언어 슬롯(English)을 한국어로 교체
  - `DungGeunMo.ttf`를 기반으로 6종의 SpriteFont 비트맵 아틀라스(`kr_font_*.png`) 및 48×32 태극기 스프라이트(`kr_flag.png`) 생성
  - Construct 3 SpriteFont의 줄 간격 공식(`charHeight × scale + lineHeight`)에 맞춰 15개 SpriteFont의 `lineHeight` 및 `charSpacing` 보정
- 번역 수정이나 커스텀 빌드를 원하시면 `scripts/translations_kr.py`와 `scripts/build_patch.py`를 참고하세요.

---

## 라이선스 및 크레딧

- **게임 저작권**: *Sheepy: A Short Adventure*의 모든 저작권은 원 제작사(MrSuicideSheep / Thomas)에 있습니다.
- **사용 폰트**: [둥근모꼴+ (DungGeunMo)](https://cactus.tistory.com/193) ([눈누](https://noonnu.cc/font_page/250)) — Public Domain (원작자: 김중태 / Fixedsys Excelsior: Darien Gavin Valentine / 변환: cactus)
- **패치 스크립트 및 번역 데이터**: MIT License ([LICENSE](LICENSE))
