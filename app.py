from flask import Flask, render_template, request, jsonify
from openai import OpenAI
import os
from pathlib import Path

# .env 파일을 직접 읽기
def load_env_file():
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8-sig') as f:  # BOM 제거를 위해 utf-8-sig 사용
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

# 환경 변수 로드
load_env_file()

app = Flask(__name__)

# OpenAI 클라이언트 초기화 (지연 로딩)
client = None

def get_openai_client():
    global client
    if client is None:
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key or api_key == 'your_api_key_here':
            raise ValueError("OPENAI_API_KEY가 .env 파일에 설정되지 않았습니다. 실제 API 키를 입력해주세요.")
        client = OpenAI(api_key=api_key)
    return client

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_game_idea():
    try:
        data = request.json
        concept = data.get('concept', '')
        game_type = data.get('game_type', '')
        
        if not concept or not game_type:
            return jsonify({'error': '컨셉과 게임방식을 모두 입력해주세요.'}), 400
        
        # GPT-4o에게 게임 아이디어 생성 요청
        prompt = f"""당신은 창의적인 게임 디자이너입니다. 다음 정보를 바탕으로 독창적이고 실현 가능한 게임 아이디어를 생성해주세요.

컨셉: {concept}
게임방식: {game_type}

다음 형식으로 상세한 게임 아이디어를 제공해주세요:

## 게임 제목
[창의적인 게임 제목]

## 핵심 컨셉
[게임의 핵심 아이디어와 독창성]

## 게임플레이
[구체적인 게임 진행 방식과 메커니즘]

## 주요 특징
- [특징 1]
- [특징 2]
- [특징 3]

## 타겟 플레이어
[어떤 플레이어들에게 적합한지]

## 수익화 전략
[게임의 수익 모델]

## 기술 스택 제안
[개발에 필요한 기술들]

독창적이고 실현 가능한 아이디어를 제시해주세요."""

        # OpenAI 클라이언트 가져오기
        openai_client = get_openai_client()
        
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "당신은 혁신적인 게임 아이디어를 생성하는 전문가입니다. 항상 창의적이고 실현 가능한 아이디어를 제공합니다."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=2000
        )
        
        game_idea = response.choices[0].message.content
        
        # 게임 컨셉 이미지 생성
        image_url = None
        try:
            image_prompt = f"A game concept art for: {concept}. {game_type} style. High quality, detailed, professional game art."
            image_response = openai_client.images.generate(
                model="dall-e-3",
                prompt=image_prompt,
                size="1024x1024",
                quality="standard",
                n=1
            )
            image_url = image_response.data[0].url
        except Exception as img_error:
            print(f"이미지 생성 오류: {img_error}")
        
        return jsonify({
            'success': True,
            'game_idea': game_idea,
            'image_url': image_url
        })
        
    except Exception as e:
        return jsonify({'error': f'오류가 발생했습니다: {str(e)}'}), 500

@app.route('/generate-character', methods=['POST'])
def generate_character():
    try:
        data = request.json
        character_type = data.get('character_type', '')
        setting = data.get('setting', '')
        traits = data.get('traits', '')
        
        if not character_type or not setting:
            return jsonify({'error': '캐릭터 타입과 배경 설정을 모두 입력해주세요.'}), 400
        
        # GPT-4o에게 캐릭터 생성 요청
        prompt = f"""당신은 창의적인 캐릭터 디자이너입니다. 다음 정보를 바탕으로 독창적이고 매력적인 게임 캐릭터를 생성해주세요.

캐릭터 타입: {character_type}
배경 설정: {setting}
특성 키워드: {traits if traits else '자유롭게'}

다음 형식으로 상세한 캐릭터 프로필을 제공해주세요:

## 캐릭터 이름
[창의적이고 기억에 남는 이름]

## 기본 정보
- **나이/종족**: [정보]
- **직업/역할**: [정보]
- **외형**: [상세한 외형 묘사]

## 성격
[캐릭터의 성격, 가치관, 행동 패턴]

## 배경 스토리
[캐릭터의 과거와 현재를 연결하는 흥미로운 스토리]

## 능력 및 스킬
- [주요 능력 1]
- [주요 능력 2]
- [주요 능력 3]

## 장비 및 아이템
[캐릭터가 사용하는 특별한 장비나 소지품]

## 목표와 동기
[캐릭터가 추구하는 목표와 그 이유]

## 대사 예시
"[캐릭터의 말투와 성격을 드러내는 대사]"

## 성장 가능성
[캐릭터가 게임 내에서 어떻게 성장할 수 있는지]

독창적이고 매력적인 캐릭터를 만들어주세요."""

        # OpenAI 클라이언트 가져오기
        openai_client = get_openai_client()
        
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "당신은 게임 캐릭터 디자인 전문가입니다. 독창적이고 생동감 있는 캐릭터를 만들어냅니다."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.9,
            max_tokens=2000
        )
        
        character = response.choices[0].message.content
        
        # 캐릭터 이미지 생성
        image_url = None
        try:
            image_prompt = f"A character portrait: {character_type} in {setting} setting"
            if traits:
                image_prompt += f", {traits}"
            image_prompt += ". High quality character art, detailed, professional game character design, front view."
            
            image_response = openai_client.images.generate(
                model="dall-e-3",
                prompt=image_prompt,
                size="1024x1024",
                quality="standard",
                n=1
            )
            image_url = image_response.data[0].url
        except Exception as img_error:
            print(f"이미지 생성 오류: {img_error}")
        
        return jsonify({
            'success': True,
            'character': character,
            'image_url': image_url
        })
        
    except Exception as e:
        return jsonify({'error': f'오류가 발생했습니다: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

