#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generates content/data-to-fill.xlsx — a fill-in form listing the site's
data, with a 상태(status) column showing what is already reflected from the
provided company materials (제품DB · IR) vs. what is still needed.

    pip install -r tools/requirements-dev.txt   # openpyxl
    python3 tools/generate_data_form.py

Status legend:
  반영됨  — already applied from the provided docs
  필요    — still missing; please provide
  선택    — optional refinement
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "content", "data-to-fill.xlsx")

HEAD_FILL = PatternFill("solid", fgColor="06202B")
HEAD_FONT = Font(color="FFFFFF", bold=True, size=11)
TITLE_FONT = Font(bold=True, size=15, color="06202B")
SUB_FONT = Font(size=10.5, color="445159")
FILL_COL = PatternFill("solid", fgColor="EAF6F5")     # 입력 칸
DONE_FILL = PatternFill("solid", fgColor="E4F0E6")    # 반영됨
NEED_FILL = PatternFill("solid", fgColor="FBE3D0")    # 필요
OPT_FILL = PatternFill("solid", fgColor="EFEDE7")     # 선택
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="top")
THIN = Side(style="thin", color="D9D6CE")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

COLS = ["위치 (페이지)", "항목", "상태", "현재 값 / 반영 내용", "✍️ 채워주실 값", "비고"]
WIDTHS = [18, 22, 10, 38, 34, 26]
STATUS_FILL = {"반영됨": DONE_FILL, "필요": NEED_FILL, "선택": OPT_FILL}


def sheet(wb, name, title, sub):
    ws = wb.create_sheet(name)
    ws["A1"] = title; ws["A1"].font = TITLE_FONT
    ws["A2"] = sub; ws["A2"].font = SUB_FONT
    ws.merge_cells("A1:F1"); ws.merge_cells("A2:F2")
    for i, c in enumerate(COLS, 1):
        cell = ws.cell(row=4, column=i, value=c)
        cell.font = HEAD_FONT; cell.fill = HEAD_FILL
        cell.alignment = Alignment(vertical="center"); cell.border = BORDER
        ws.column_dimensions[get_column_letter(i)].width = WIDTHS[i - 1]
    ws.freeze_panes = "A5"; ws.row_dimensions[4].height = 22
    return ws


def rows(ws, data, start=5):
    r = start
    for loc, item, status, cur, hint, note in data:
        ws.cell(row=r, column=1, value=loc).alignment = WRAP
        ws.cell(row=r, column=2, value=item).alignment = WRAP
        st = ws.cell(row=r, column=3, value=status); st.alignment = CENTER
        st.fill = STATUS_FILL.get(status, OPT_FILL); st.font = Font(bold=True, size=10)
        ws.cell(row=r, column=4, value=cur).alignment = WRAP
        fill = ws.cell(row=r, column=5, value=hint); fill.alignment = WRAP
        fill.font = Font(size=9.5, italic=True, color="9AA6A0")
        if status != "반영됨":
            fill.fill = FILL_COL
        ws.cell(row=r, column=6, value=note).alignment = WRAP
        for c in range(1, 7):
            ws.cell(row=r, column=c).border = BORDER
        ws.row_dimensions[r].height = 32
        r += 1
    return r


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb = Workbook(); wb.remove(wb.active)

    # ---- 안내 ----
    g = wb.create_sheet("안내"); g.sheet_view.showGridLines = False
    g["A1"] = "컬리버 웹사이트 — 데이터 입력 양식"
    g["A1"].font = Font(bold=True, size=16, color="06202B")
    lines = [
        "",
        "컬리버(CULIVER) 회사 홈페이지에 들어가는 데이터 가운데 '무엇이 반영됐고, 무엇이 아직 필요한지'를 정리한 양식입니다. 제공해주신 자료(제품DB·IR)에 있는 내용만 반영했고, 자료에 없는 값은 임의로 채우지 않았습니다.",
        "",
        "상태 표시",
        "• 반영됨 (초록) — 주신 자료로 이미 사이트에 적용된 항목입니다. 확인만 해주세요. 수정이 필요하면 '채워주실 값'에 적어주세요.",
        "• 필요 (주황) — 자료에 없어 사이트에 표기하지 못했거나 '준비 중'인 항목입니다. 이걸 우선 채워주세요.",
        "• 선택 (회색) — 있으면 더 좋은 보완 항목입니다.",
        "",
        "사용법",
        "1. '필요'(주황) 항목의 하늘색 '✍️ 채워주실 값' 칸을 먼저 채워주세요.",
        "2. '반영됨' 항목은 내용이 맞는지 확인만 하시고, 고칠 게 있을 때만 값을 적어주세요.",
        "3. 다 채운 파일을 전달해주시면 사이트에 반영합니다.",
        "",
        "이 양식에 없는 것",
        "• 뉴스 기사 — /admin.html 관리자 페이지에서 직접 작성·수정 (이미지 업로드·6개 언어 지원).",
        "• 이미지·PDF 파일 — 제품·현장 사진, IR 자료 등은 파일로 함께 전달해주세요 (④ 탭 참고).",
        "• 자료에 없는 내용은 사이트에 임의로 적지 않았습니다. ‘필요’ 항목이 채워져야 해당 내용을 쓸 수 있습니다.",
    ]
    for i, ln in enumerate(lines, 3):
        cell = g.cell(row=i, column=1, value=ln)
        cell.font = Font(bold=ln in ("상태 표시", "사용법", "이 양식에 없는 것"), size=11)
        cell.alignment = Alignment(wrap_text=True)
    g.column_dimensions["A"].width = 120

    # ---- ① 회사 기본정보 ----
    ws = sheet(wb, "① 회사 기본정보", "① 회사 기본정보",
               "푸터·문의·회사소개에 노출. ‘필요’ 항목(이메일·전화·주소·문의 수신 주소)을 우선 채워주세요.")
    rows(ws, [
        ("전체", "회사명", "반영됨", "컬리버 / CULIVER", "수정 시 기입", ""),
        ("회사소개", "대표이사", "반영됨", "정석", "수정 시 기입", ""),
        ("회사소개·홈", "설립 연도", "반영됨", "2024년", "수정 시 기입", ""),
        ("푸터·문의·회사소개", "본사 소재지", "반영됨", "전남 순천시 (시 단위까지만 표기)", "수정 시 기입", "상세 주소는 아래 ‘필요’ 항목"),
        ("푸터·문의", "홈페이지", "반영됨", "culiver.ai", "수정 시 기입", ""),
        ("푸터·문의", "대표 이메일", "필요", "미표기 (문의는 폼으로만)", "표시용 대표 이메일 주소", ""),
        ("푸터·문의", "대표 전화", "필요", "미표기", "표시용 대표 전화번호", ""),
        ("푸터·문의", "상세 주소", "필요", "미표기 (전남 순천시까지만)", "도로명 주소 (건물·호수 포함)", ""),
        ("문의 폼 수신", "문의 접수 이메일", "필요", "환경변수 CONTACT_TO_EMAIL 미설정 — 설정 전에는 문의 메일이 발송되지 않음", "폼 제출을 받을 이메일 주소", "Vercel 환경변수로 설정"),
        ("푸터 하단", "사업자 정보", "필요", "미표기", "법인명(법인 형태 포함)·사업자등록번호", "법적 표기용"),
    ])

    # ---- ② 솔루션·제품 ----
    ws = sheet(wb, "② 솔루션·제품", "② 솔루션 · 제품",
               "제품DB·IR에 있는 설명만 반영했습니다. 도입 절차·가격·사양은 자료에 없어 사이트에 적지 않았습니다.")
    rows(ws, [
        ("솔루션·홈", "통합 솔루션", "반영됨", "흰다리새우 육상 양식 통합 솔루션 — 사료 · 미생물 · 수질 · 질병 진단 · 데이터", "보완 시 기입", ""),
        ("제품", "컬리버 1호", "반영됨", "미생물제제 · 양산중 · 6종 조합 · 특허 출원 중", "보완 시 기입", ""),
        ("제품", "숨쉘 SUMSHELL", "반영됨", "굴패각 소성분말 pH 완충제 · 양산중 · 시험성적서 보유", "보완 시 기입", ""),
        ("제품", "Shrimp365", "반영됨", "AI 새우양식 통합관리 플랫폼(SaaS) · 웹·앱 · 운영중", "보완 시 기입", ""),
        ("솔루션", "도입 절차 · 일정 · 비용", "필요", "미표기 (‘문의 주시면 안내’로만 표기)", "도입 단계, 단계별 소요 기간, 비용 구조, 양식장이 준비할 것", "자료에 없어 임의로 적지 않음"),
        ("솔루션·문의", "첫 상담 조건", "필요", "미표기", "첫 상담이 무료인지, 방문 상담 여부, 상담 방식", ""),
        ("솔루션", "PCR 검사 · 수질 측정 수행 주체", "필요", "‘주 1회 PCR’, ‘매일 3회 측정’ 횟수만 표기", "컬리버 직원이 하는지 양식장이 하는지, 결과 전달 방식", ""),
        ("제품", "제품별 가격 · 주문 방법", "필요", "미표기 (문의 폼으로 연결)", "사료 · 컬리버 1호 · 숨쉘 · Shrimp365 각각의 가격, 최소 주문, 구독 조건, 구매처", "공개 가능한 범위에서"),
        ("제품", "제품 세부 사양", "필요", "제품DB의 한 줄 설명만 표기", "컬리버 1호: 균주명 6종·사용량·포장 / 숨쉘: 사용량·pH 범위·시험성적서 내용 / Shrimp365: 기능·지원 기기·AI가 하는 일 / 사료: 제조사·규격", ""),
    ])

    # ---- ③ 지표·IR ----
    ws = sheet(wb, "③ 지표 · IR", "③ 지표 · 투자정보(IR)",
               "IR 자료의 수치는 ‘컬리버 사업 자료 기준’으로만 표기했습니다. 근거와 확정 일자를 알려주시면 정확히 적겠습니다.")
    rows(ws, [
        ("홈·솔루션·지속가능경영·투자정보", "성과 수치", "반영됨", "생존율 70% · 수질 정상화 기간 7일 · 미생물 비용 65% 절감", "갱신 시 기입", "‘컬리버 사업 자료 기준 수치’로 표기"),
        ("홈·솔루션·지속가능경영·투자정보", "성과 수치의 근거", "필요", "근거 미표기", "70% / 7일 / -65% 각각: 어느 양식장에서, 언제, 무엇과 비교한 수치인지", "근거가 없으면 수치 설명을 더 쓸 수 없음"),
        ("투자정보", "시장 지표", "반영됨", "글로벌 양식 160조 · 국내 자급률 10%", "갱신 시 기입 (출처 포함)", "IR 자료 반영"),
        ("투자정보", "매출 로드맵(목표)", "반영됨", "’25 5.5억 → ’27 58억 → ’30 271억 → ’33 730억", "갱신 시 기입", "‘사업계획상의 목표치이며 실적이 아님’으로 명시"),
        ("투자정보", "2025년 실제 매출", "필요", "미표기 (목표 5.5억만 표기)", "2025년 확정 매출과 목표 대비 달성 여부", "이미 지난 연도의 목표를 그대로 두고 있음"),
        ("투자정보", "인증·실적", "반영됨", "TIPS·기업부설연구소·벤처기업확인·전남 청년기업·순천대 강소지역기업·청창사 우수 졸업·Shrimp365 상표·아쿠아포닉스 특허·복합 유용미생물 특허 출원 중", "추가 시 기입", ""),
        ("투자정보", "상표·특허·인증 번호와 일자", "필요", "명칭만 표기", "상표 등록번호, 특허 등록/출원번호, 각 인증의 확인서 번호와 취득일", ""),
        ("회사소개·뉴스룸", "TIPS 선정 시점", "필요", "뉴스(2024.12)와 연혁(2025)에 다르게 적혀 있음", "정확한 선정 연·월", "자료 안에서 서로 다름"),
        ("회사소개", "법인 설립 · Shrimp365 출시 일자", "필요", "연도만 표기 (2024 / 2026)", "법인 설립 연·월·일, Shrimp365 출시 연·월", ""),
        ("투자정보", "재무 실적(매출·이익·인원)", "선택", "미표기", "공개 가능한 확정 실적 수치", ""),
    ])

    # ---- ④ 자료·파일 ----
    ws = sheet(wb, "④ 자료·파일", "④ 사진 · 글 · 다운로드 자료",
               "파일로 전달해주세요. 받기 전까지 사이트는 사진 없이 도면·도식으로 구성되어 있고, 자료는 ‘준비 중’으로 표시됩니다.")
    rows(ws, [
        ("홈 (첫 화면)", "홈 대표 이미지", "선택", "사진 없이 직접 그린 수조 개념도(선 도면)로 구성. 예전 스톡 배경 이미지는 삭제함", "컬리버 양식장 전경 사진 (가로, 고해상도)", "사진을 받으면 도면과 함께 쓸지 검토"),
        ("홈·솔루션·회사소개", "현장 사진", "필요", "사진 없음 (수조 개념도와 도식으로 구성)", "양식장·연구소·작업 현장 사진 파일", "흰다리새우 사진 포함"),
        ("제품", "제품 사진", "필요", "사진 없음", "컬리버 1호 · 숨쉘 실물 사진, Shrimp365 화면 캡처", "제품DB에 파일명만 있고 실물 미첨부"),
        ("뉴스룸", "실제 뉴스 기사", "필요", "자료에 있던 2건만 게시 (복합 유용미생물제제 출시 2025.05 / 연구소·벤처·TIPS 2024.12). 사진 없음", "실제 보도자료·소식의 제목, 날짜, 본문, 사진", "관리자 페이지(/admin.html)에서 직접 올려도 됩니다"),
        ("회사소개", "대표이사 인사말", "필요", "미게재 (회사 소개 문단으로 대체)", "대표이사가 직접 쓰거나 승인한 인사말 원문", "임의로 작성하지 않음"),
        ("투자정보", "IR 자료(IR Deck)", "필요", "사이트에 없음 (받으면 자료 항목 추가)", "게시용 PDF 파일", "주신 IR 자료를 그대로 공개할지 확인 필요"),
        ("투자정보", "감사보고서", "필요", "사이트에 없음 (받으면 자료 항목 추가)", "PDF 파일", ""),
        ("회사소개", "대표이사 사진", "선택", "미표기", "사진 파일", ""),
        ("지속가능경영", "지속가능경영 보고서", "선택", "사이트에 없음 (받으면 자료 항목 추가)", "PDF 파일", ""),
    ])

    # ---- ⑤ 채용 ----
    ws = sheet(wb, "⑤ 채용 공고", "⑤ 채용 공고",
               "현재 채용 페이지는 ‘진행 중인 공고 없음’으로 표시하고 문의 폼으로 연결합니다. 실제 공고를 주시면 게시합니다.")
    rows(ws, [
        ("채용", "실제 채용 공고", "필요", "게시된 공고 없음", "직무명·담당 업무·자격 요건·근무지·고용 형태·마감일", "모집이 없으면 그대로 둡니다"),
        ("채용", "채용 절차", "필요", "서류 → 실무 면접 → 최종 면접 → 입사 (일반적인 절차로 표기)", "실제 채용 절차", "자료에 없던 내용이라 확인 필요"),
        ("채용", "지원 방법", "선택", "문의 폼(유형: 채용)으로 연결", "지원 이메일·채용 사이트 링크 등", ""),
        ("채용", "복지·근무 환경", "선택", "미표기", "소개하고 싶은 제도·환경", ""),
    ])

    wb.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
