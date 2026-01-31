# Sound Factory

> [English](README.md)

AI 기반 게임 사운드 에셋 제작 도구입니다. Streamlit 웹 인터페이스를 통해 SFX, 앰비언스, 캐릭터 보이스를 생성할 수 있습니다.

## 요구사항

- Python 3.12+
- [VARCO API Key](https://api.varco.ai) (회원가입 후 발급)

## 설치

```bash
pip install -r requirements.txt
```

`.env.example`을 `.env`로 복사한 뒤 API 키를 설정합니다:

```bash
cp .env.example .env
```

```
VARCO_API_KEY=your_api_key_here
```

`.env` 파일에 키를 설정하면 앱에서 자동으로 입력됩니다. 미설정 시 사이드바에서 직접 입력할 수 있습니다.

## 실행

```bash
python -m streamlit run app.py
```

브라우저에서 http://localhost:8501 에 접속합니다.

## 기능

### 개별 API

| 탭 | 기능 | 입력 |
|---|---|---|
| Text to Sound | 텍스트 프롬프트로 SFX/앰비언스 생성 | 프롬프트, 샘플 수, 모델 버전 |
| Variation | 원본 톤 유지하면서 변형 버전 생성 | 오디오 파일, 변화 강도(0~3), 영역 지정 |
| Mono to Stereo | 모노를 스테레오로 확장 | 오디오 파일 |
| Looping | 끊김 없는 무한 루프 생성 | 오디오 파일, 보존 영역 |
| Conversion | 소스를 레퍼런스 스타일로 변환 | 소스 + 레퍼런스 오디오, 변환 비율 |
| Enhance | 배경 잡음 제거 및 음질 향상 | 오디오 파일 |

### 파이프라인

게임 오디오 제작에 자주 사용되는 세 가지 프리셋 워크플로우를 제공합니다.

**SFX 라이브러리**
```
Text to Sound → Variation → Mono to Stereo
```
프롬프트 하나로 여러 변형의 스테레오 SFX 에셋을 일괄 생성합니다.

**앰비언스 루프**
```
Text to Sound → Mono to Stereo → Looping
```
무한 반복 가능한 스테레오 배경음을 생성합니다.

**몬스터 보이스**
```
Enhance → Conversion → Mono to Stereo
```
홈레코딩 대사를 노이즈 제거 후 몬스터/크리쳐 보이스로 변환합니다.

## 프로젝트 구조

```
sound-factory/
├── app.py              # Streamlit UI
├── varco_client.py     # VARCO Sound API 클라이언트
├── requirements.txt
├── .env.example
└── README.md
```

## API 참고

- Base URL: `https://openapi.ai.nc.com/sound/varco/v1/api`
- 인증: 요청 헤더에 `OPENAPI_KEY` 포함
- 응답: base64 인코딩된 WAV 오디오
- [VARCO API 문서](https://api.varco.ai/ko/docs/sound-overview?version=0)
