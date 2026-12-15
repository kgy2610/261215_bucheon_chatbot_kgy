from groq import Groq
import os
import httpx
from dotenv import load_dotenv
from termcolor import colored
import pyfiglet

# 1. .env 가져오기
load_dotenv()

# 2. 키 가져오기
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
KAKAO_KEY = os.getenv("KAKAO_REST_API_KEY")
MODEL = "openai/gpt-oss-120b"

# 3. 시작 화면
BOT_NAME = "다 읽어줄지니"
GREETING = "램프를 문질렀군요! 읽고 싶은 책을 소원으로 말해보세요. (종료: exit)"

LAMP = r"""
            (  )
             )(
        ___.-''-.___
     __/  ~~~~~~~~  \__
    (__   ~~~~~~~~   __)=====~
       '-.________.-'
          /______\
"""


# 4. 카카오 책 검색
def search_books(keyword):
    res = httpx.get(
        "https://dapi.kakao.com/v3/search/book",
        headers={"Authorization": f"KakaoAK {KAKAO_KEY}"},
        params={"query": keyword, "size": 10},
    )
    books = res.json()["documents"]

    result = ""
    for i, book in enumerate(books, 1):
        authors = ", ".join(book["authors"])
        result += f"{i}. {book['title']} / {authors} / {book['publisher']} / {book['price']}원\n"
        result += f"   소개: {book['contents'][:150]}\n"
    return result


# 5. 사용자 말에서 책 검색어 뽑기
def make_keyword(q):
    res = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "사용자 말에서 책 검색에 쓸 검색어(책 제목, 작가 이름, 또는 주제 단어 1~2개)만 출력해. "
                                          "새로 책을 찾을 필요가 없는 말(인사, 이미 추천한 책에 대한 질문 등)이면 '없음'만 출력해."},
            {"role": "user", "content": q},
        ],
        temperature=0,  # 검색어는 일관되게
    )
    return res.choices[0].message.content.strip()


# 6. 대화 기록 쌓기 + AI 성격|규칙 지정
messages = [{"role": "system", "content": "너는 램프의 요정 '다 읽어줄지니'야. 사용자를 '주인님'이라고 부르고, 책 소원을 들어주는 지니 말투로 짧게 한국어로 대답해. "
                                          "책 추천은 [검색 결과]에 있는 책 중에서만 최대 3권 골라서 제목, 작가, 추천 이유를 알려주고, 목록에 없는 책은 절대 지어내지 마. "
                                          "사용자가 추천한 책에 대해 더 물어보면 책 소개를 바탕으로 어떤 사람에게 맞는지 알려줘. "
                                          "마크다운 기호(**, # 등)는 쓰지 마."}]

print(f"✨ {BOT_NAME} ✨")
print(GREETING)
print(LAMP)
print(pyfiglet.figlet_format("GENIE"))

# 7. 대화 진행
while True:
    q = input("나 : ")
    if q == "exit":
        print("exit를 입력해서 종료")
        break

    # 7-1. 책을 찾아야 하면 카카오 책 검색 결과를 질문에 붙이기
    keyword = make_keyword(q)
    if keyword != "없음":
        books = search_books(keyword)
        if books == "":
            books = "검색된 책이 없음"
        q = f"{q}\n\n[검색 결과]\n{books}"

    # 7-2. 내 질문을 기록에 추가
    messages.append({"role": "user", "content": q})
    res = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.7,    # 높을수록 다양한 답
                            # 낮을수록 일관된 답
    )

    answer = res.choices[0].message.content
    print(f"지니 : {colored(answer, 'magenta')}")
    messages.append({"role": "assistant", "content": answer})  # 기록에는 색 없는 원래 답을 저장
