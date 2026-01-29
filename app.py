import streamlit as st
import pandas as pd
import re
from io import BytesIO

# 웹 페이지 설정
st.set_page_config(page_title="로또 번호 분석기", layout="wide")

st.title("🎰 로또 데이터 분석 대시보드")
st.write("텍스트 데이터를 아래에 붙여넣고 분석 버튼을 누르세요.")

# 1. 데이터 입력창
raw_data = st.text_area("로또 데이터를 입력하세요:", height=300, placeholder="사용자필터1|4~6개|01 02 ...")

if st.button("🚀 데이터 분석 시작"):
    if raw_data:
        # --- [기존 로직 시작] ---
        lists = []
        for line in raw_data.strip().splitlines():
            if "|4~6개|" in line:
                numbers = re.findall(r'\b\d{2}\b', line.split("|4~6개|")[1])
                lists.append(numbers)

        if not lists:
            st.error("데이터 형식이 올바르지 않습니다.")
        else:
            # 빈도수 계산
            freq = {str(i).zfill(2): 0 for i in range(1, 46)}
            for lst in lists:
                for num in lst:
                    freq[num] += 1

            rows = []
            for num in sorted(freq.keys()):
                count = freq[num]
                percent = round((count / len(lists)) * 100, 2)
                category = "초강세" if percent >= 90 else ("강세" if percent >= 80 else "일반")
                rows.append([num, count, percent, category])

            df_full = pd.DataFrame(rows, columns=["번호", "빈도수", "퍼센트(%)", "구분"])
            # --- [기존 로직 끝] ---

            # 2. 화면 결과 출력
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🔥 80% 이상 강세 번호")
                df_80 = df_full[df_full["퍼센트(%)"] >= 80]
                st.dataframe(df_80, use_container_width=True)

            with col2:
                st.subheader("📊 전체 데이터 요약")
                st.write(f"총 분석 필터 개수: {len(lists)}개")
                st.dataframe(df_full, height=400)

            # 3. 엑셀 다운로드 기능
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df_full.to_excel(writer, index=False, sheet_name='Sheet1')
            
            st.download_button(
                label="📥 분석 결과 엑셀로 다운로드",
                data=output.getvalue(),
                file_name="lotto_analysis.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    else:
        st.warning("데이터를 먼저 입력해주세요!")