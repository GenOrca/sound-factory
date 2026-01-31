# Sound Factory

VARCO Sound API를 활용한 인디 게임 사운드 리소스 제작 도구입니다.

## 요구사항

- Python 3.12+
- [VARCO API Key](https://api.varco.ai) (회원가입 후 발급)

## 설치

```bash
pip install -r requirements.txt
```

## 실행

```bash
python -m streamlit run app.py
```

브라우저에서 http://localhost:8501 접속 후 사이드바에 API 키를 입력합니다.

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

### Pipeline (자동 워크플로우)

세 가지 프리셋 파이프라인을 제공합니다.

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
└── README.md
```

## API 참고

- Base URL: `https://openapi.ai.nc.com/sound/varco/v1/api`
- 인증: 요청 헤더에 `OPENAPI_KEY` 포함
- 응답: base64 인코딩된 WAV 오디오
- [VARCO API 문서](https://api.varco.ai/ko/docs/sound-overview?version=0)
