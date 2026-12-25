from __future__ import annotations

import os
import textwrap
import time
from datetime import date, datetime, timedelta
from html import escape
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage

from prompt import USER_PROMPT_FOR_MAIN_AGENT, WEDDING_PLANNER_AGENT_PROMPT


APP_TITLE = "Multi-Agent Wedding Planner"
MODEL_NAME = "gemini-3.5-flash-lite"
REQUIRED_KEYS = ("GOOGLE_API_KEY", "TAVILY_API_KEY")

STYLE_OPTIONS = [
    "Modern",
    "Romantic",
    "Classic",
    "Garden",
    "Minimal",
    "Luxury",
    "Cultural fusion",
    "Destination",
    "Eco-conscious",
    "Black tie",
]

PRIORITY_OPTIONS = [
    "Venue shortlist",
    "Vendor research",
    "Budget allocation",
    "Guest experience",
    "Timeline",
    "Design direction",
    "Risk management",
    "Travel logistics",
]


load_dotenv()
st.set_page_config(page_title=APP_TITLE, page_icon=None, layout="wide", initial_sidebar_state="expanded")


def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Lato:wght@400;600;700&display=swap');

        :root {
            --ink: #2c1a1d;
            --ink-soft: #4e232a;
            --muted: #6e5558;
            --line: #e4d4b7;
            --line-strong: #c9a962;
            --panel: #fffdf8;
            --surface: #f6efe2;
            --surface-strong: #eee2ce;
            --sidebar: #381019;
            --sidebar-field: #260a10;
            --burgundy: #6b1d2a;
            --burgundy-deep: #4e131d;
            --gold: #a47e2c;
            --gold-soft: #c9a962;
            --champagne: #e8d6ae;
            --marigold: #c78b2a;
            --success: #24614a;
            --danger: #8f2d32;
            --shadow: 0 12px 32px rgba(64, 24, 30, 0.07);
            --font-serif: "Cormorant Garamond", Georgia, "Times New Roman", serif;
            --font-sans: "Lato", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }

        [data-testid="stAppViewContainer"] {
            font-family: var(--font-sans);
            background-color: var(--surface);
            background-image:
                radial-gradient(circle at 8% -6%, rgba(107, 29, 42, 0.065), transparent 28rem),
                radial-gradient(circle at 92% 4%, rgba(199, 139, 42, 0.075), transparent 26rem),
                url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'%3E%3Cg fill='none' stroke='%23b59045' stroke-opacity='0.065' stroke-width='0.8'%3E%3Ccircle cx='60' cy='60' r='2.5'/%3E%3Cpath d='M60 48c3 5 3 9 0 12-3-3-3-7 0-12zm0 24c3-5 3-9 0-12-3 3-3 7 0 12zm-12-12c5-3 9-3 12 0-3 3-7 3-12 0zm24 0c-5-3-9-3-12 0 3 3 7 3 12 0z'/%3E%3Ccircle cx='0' cy='0' r='1.5'/%3E%3Ccircle cx='120' cy='0' r='1.5'/%3E%3Ccircle cx='0' cy='120' r='1.5'/%3E%3Ccircle cx='120' cy='120' r='1.5'/%3E%3C/g%3E%3C/svg%3E"),
                linear-gradient(180deg, #faf4e9 0%, var(--surface) 22rem, #f3eadb 100%);
            color: var(--ink);
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        #MainMenu, footer {
            visibility: hidden;
        }

        .block-container {
            max-width: 1240px;
            padding-top: 1.25rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3, p, div, span, label {
            letter-spacing: 0.005em;
        }

        .app-header {
            align-items: end;
            background-color: var(--panel);
            background-image:
                url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='180' viewBox='0 0 240 180'%3E%3Cg fill='none' opacity='0.34'%3E%3Cpath d='M235 8c-26 22-48 48-78 62-22 10-42 12-66 26' stroke='%23a47e2c' stroke-width='1.1'/%3E%3Cpath d='M222 18c-8 16-22 24-36 22 6-14 20-24 36-22zm-34 26c-4 18-16 30-32 32 4-16 16-28 32-32zm18-38c-12 10-16 24-12 36 12-8 18-22 12-36z' fill='%23c9a962' fill-opacity='0.28' stroke='%23a47e2c' stroke-width='0.75'/%3E%3Ccircle cx='186' cy='46' r='20' fill='%236b1d2a' fill-opacity='0.22' stroke='%236b1d2a' stroke-opacity='0.45' stroke-width='0.9'/%3E%3Cpath d='M186 31c8 2 13 8 13 15s-6 13-13 13-13-6-13-13 6-12 13-12c5 0 9 4 9 9s-4 9-9 9-8-3-8-7' stroke='%236b1d2a' stroke-opacity='0.6' stroke-width='0.9'/%3E%3Ccircle cx='144' cy='62' r='11' fill='%23c78b2a' fill-opacity='0.24' stroke='%23b0771e' stroke-opacity='0.5' stroke-width='0.8'/%3E%3Cpath d='M144 51v22m-11-11h22m-19-8l16 16m0-16l-16 16' stroke='%23c78b2a' stroke-opacity='0.55' stroke-width='0.8'/%3E%3Ccircle cx='144' cy='62' r='3.5' fill='%23996215' fill-opacity='0.45'/%3E%3Cg transform='translate(160 88)'%3E%3Cpath d='M0-9c3 4 3 7 0 9-3-2-3-5 0-9zm0 18c3-4 3-7 0-9-3 2-3 5 0 9zm-9-9c4-3 7-3 9 0-2 3-5 3-9 0zm18 0c-4-3-7-3-9 0 2 3 5 3 9 0z' fill='%23fffaf0' stroke='%23a47e2c' stroke-width='0.75'/%3E%3Ccircle r='2' fill='%23c9a962'/%3E%3C/g%3E%3Cg transform='translate(216 92)'%3E%3Cpath d='M0-7c2.5 3 2.5 5.5 0 7-2.5-1.5-2.5-4 0-7zm0 14c2.5-3 2.5-5.5 0-7-2.5 1.5-2.5 4 0 7zm-7-7c3-2.5 5.5-2.5 7 0-1.5 2.5-4 2.5-7 0zm14 0c-3-2.5-5.5-2.5-7 0 1.5 2.5 4 2.5 7 0z' fill='%23fffaf0' stroke='%23a47e2c' stroke-width='0.7'/%3E%3Ccircle r='1.6' fill='%23c9a962'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E"),
                url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='90' viewBox='0 0 140 90'%3E%3Cg fill='none' opacity='0.26'%3E%3Cpath d='M6 84c18-16 38-24 64-28' stroke='%23a47e2c' stroke-width='1'/%3E%3Cpath d='M16 74c2-12 10-20 22-22-2 12-10 20-22 22zm24-10c4-10 12-16 22-16-4 10-12 16-22 16z' fill='%23c9a962' fill-opacity='0.26' stroke='%23a47e2c' stroke-width='0.7'/%3E%3Ccircle cx='34' cy='58' r='8' fill='%236b1d2a' fill-opacity='0.22' stroke='%236b1d2a' stroke-opacity='0.45' stroke-width='0.75'/%3E%3Ccircle cx='34' cy='58' r='3' fill='%236b1d2a' fill-opacity='0.35'/%3E%3Cg transform='translate(58 70)'%3E%3Cpath d='M0-6c2 2.5 2 4.5 0 6-2-1.5-2-3.5 0-6zm0 12c2-2.5 2-4.5 0-6-2 1.5-2 3.5 0 6zm-6-6c2.5-2 4.5-2 6 0-1.5 2-3.5 2-6 0zm12 0c-2.5-2-4.5-2-6 0 1.5 2 3.5 2 6 0z' fill='%23fffaf0' stroke='%23a47e2c' stroke-width='0.65'/%3E%3Ccircle r='1.5' fill='%23c9a962'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E"),
                linear-gradient(135deg, #fffdf9 0%, #fcf6ea 58%, #f8ece5 100%);
            background-position: right top, left bottom, center;
            background-repeat: no-repeat, no-repeat, no-repeat;
            border: 1px solid var(--line-strong);
            border-top: 4px solid var(--burgundy);
            border-radius: 6px;
            box-shadow: var(--shadow), inset 0 0 0 1px rgba(255, 253, 248, 0.9);
            display: grid;
            gap: 1.25rem;
            grid-template-columns: minmax(0, 1fr) auto;
            outline: 1px solid rgba(164, 126, 44, 0.24);
            outline-offset: -8px;
            padding: 1.65rem 1.85rem 1.55rem;
            margin-bottom: 1.35rem;
        }

        .app-kicker {
            color: var(--gold);
            font-family: var(--font-sans);
            font-size: 0.86rem;
            font-weight: 700;
            letter-spacing: 0.16em;
            text-transform: uppercase;
            margin-bottom: 0.4rem;
        }

        .app-kicker::before {
            content: "✦  ";
            color: var(--burgundy);
            font-size: 0.8rem;
        }

        .app-header h1.app-title,
        .app-title {
            color: var(--burgundy-deep) !important;
            font-family: var(--font-serif) !important;
            font-size: 3.45rem !important;
            font-weight: 700 !important;
            line-height: 1.05 !important;
            margin: 0 0 0.55rem !important;
            padding: 0 !important;
        }

        .app-header p.app-subtitle,
        .app-subtitle {
            color: var(--muted) !important;
            font-family: var(--font-sans) !important;
            font-size: 1.2rem !important;
            line-height: 1.55 !important;
            max-width: 760px;
            margin: 0 !important;
        }

        .header-chips {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            justify-content: flex-end;
            max-width: 360px;
            position: relative;
            z-index: 1;
        }

        .header-chip {
            background: rgba(255, 252, 244, 0.92);
            border: 1px solid rgba(164, 126, 44, 0.45);
            border-radius: 999px;
            color: var(--burgundy);
            font-size: 0.84rem;
            font-weight: 700;
            letter-spacing: 0.03em;
            padding: 0.3rem 0.78rem;
            white-space: nowrap;
        }

        .summary-grid {
            display: grid;
            gap: 0.9rem;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            margin: 0 0 1.15rem;
        }

        .summary-card {
            background: var(--panel);
            border: 1px solid var(--line);
            border-top: 2px solid var(--gold-soft);
            border-radius: 6px;
            box-shadow: 0 8px 24px rgba(64, 24, 30, 0.045);
            min-height: 6rem;
            padding: 0.95rem 1rem;
        }

        .summary-card .label {
            color: var(--gold);
            display: block;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            margin-bottom: 0.35rem;
            text-transform: uppercase;
        }

        .summary-card .value {
            color: var(--burgundy-deep);
            display: block;
            font-family: var(--font-serif);
            font-size: 1.6rem;
            font-weight: 700;
            line-height: 1.12;
            margin-bottom: 0.22rem;
        }

        .summary-card .note {
            color: var(--muted);
            display: block;
            font-size: 0.82rem;
            line-height: 1.3;
        }

        .section-label {
            align-items: center;
            color: var(--burgundy-deep);
            display: flex;
            font-family: var(--font-serif);
            font-weight: 700;
            font-size: 1.55rem;
            gap: 0.7rem;
            margin: 0.25rem 0 0.7rem;
        }

        .section-label::before {
            content: "";
            background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24'%3E%3Cpath d='M12 2c2.5 4.2 2.5 7.2 0 10-2.5-2.8-2.5-5.8 0-10zm0 20c2.5-4.2 2.5-7.2 0-10-2.5 2.8-2.5 5.8 0 10zM2 12c4.2-2.5 7.2-2.5 10 0-2.8 2.5-5.8 2.5-10 0zm20 0c-4.2-2.5-7.2-2.5-10 0 2.8 2.5 5.8 2.5 10 0z' fill='%23c9a962' fill-opacity='0.35' stroke='%23a47e2c' stroke-width='1.1'/%3E%3Ccircle cx='12' cy='12' r='2.4' fill='%236b1d2a'/%3E%3C/svg%3E") center / contain no-repeat;
            display: inline-block;
            flex-shrink: 0;
            height: 1.05rem;
            width: 1.05rem;
        }

        .section-label::after {
            background: linear-gradient(90deg, rgba(164, 126, 44, 0.55) 0%, rgba(164, 126, 44, 0.14) 70%, transparent 100%);
            content: "";
            flex: 1;
            height: 1px;
            margin-top: 0.15rem;
        }

        .field-group-title {
            border-bottom: 1px solid rgba(201, 169, 98, 0.35);
            color: var(--gold);
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            margin: 0.45rem 0 0.7rem;
            padding-bottom: 0.3rem;
            text-transform: uppercase;
        }

        [data-testid="stForm"] {
            background: var(--panel);
            border: 1px solid var(--line-strong);
            border-top: 3px solid var(--burgundy);
            border-radius: 6px;
            box-shadow: var(--shadow), inset 0 1px 0 rgba(255, 255, 255, 0.9);
            padding: 1.2rem 1.25rem 1.3rem;
        }

        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label,
        [data-testid="stForm"] label,
        [data-testid="stForm"] p {
            color: var(--ink-soft) !important;
            font-weight: 600;
        }

        .stTextInput input,
        .stNumberInput input,
        .stDateInput input,
        .stTextArea textarea {
            background: #fffefa !important;
            border: 1px solid var(--line) !important;
            border-radius: 6px !important;
            box-shadow: none !important;
            color: var(--ink) !important;
        }

        .stTextInput input:focus,
        .stNumberInput input:focus,
        .stDateInput input:focus,
        .stTextArea textarea:focus {
            border-color: var(--gold) !important;
            box-shadow: 0 0 0 3px rgba(164, 126, 44, 0.16) !important;
        }

        div[data-baseweb="select"] > div {
            background: #fffefa !important;
            border-color: var(--line) !important;
            border-radius: 6px !important;
            color: var(--ink) !important;
            min-height: 2.65rem;
        }

        div[data-baseweb="select"] span,
        div[data-baseweb="select"] svg {
            color: var(--ink) !important;
            fill: var(--ink) !important;
        }

        div[data-baseweb="tag"] {
            background: rgba(107, 29, 42, 0.08) !important;
            border: 1px solid rgba(164, 126, 44, 0.42) !important;
            border-radius: 999px !important;
        }

        div[data-baseweb="tag"] span {
            color: var(--burgundy-deep) !important;
            font-weight: 600 !important;
        }

        div[data-baseweb="tag"] svg {
            fill: var(--burgundy) !important;
        }

        .stSlider [data-baseweb="slider"] [role="slider"] {
            background: var(--burgundy) !important;
            border: 2px solid var(--champagne) !important;
            box-shadow: 0 2px 6px rgba(78, 19, 29, 0.25) !important;
        }

        .stSlider [data-baseweb="slider"] > div > div > div {
            background: var(--gold-soft) !important;
        }

        .stSlider [data-baseweb="slider"] > div {
            color: var(--burgundy) !important;
        }

        [data-testid="stSidebar"] {
            background-color: var(--sidebar);
            background-image:
                url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180' viewBox='0 0 180 180'%3E%3Cg fill='none' stroke='%23e8d6ae' stroke-opacity='0.09' stroke-width='0.9'%3E%3Cpath d='M10 170c32-24 56-56 76-94'/%3E%3Ccircle cx='54' cy='128' r='16'/%3E%3Cpath d='M54 118c6 1 10 5 10 10s-5 10-10 10-10-4-10-10 4-8 10-8'/%3E%3Cpath d='M28 148c8-14 18-20 30-20-6 12-16 20-30 20zm48-34c4-14 14-22 26-24-4 14-14 22-26 24z'/%3E%3Cg transform='translate(114 128)'%3E%3Cpath d='M0-8c3 3.5 3 6.5 0 8-3-1.5-3-4.5 0-8zm0 16c3-3.5 3-6.5 0-8-3 1.5-3 4.5 0 8zm-8-8c3.5-3 6.5-3 8 0-1.5 3-4.5 3-8 0zm16 0c-3.5-3-6.5-3-8 0 1.5 3 4.5 3 8 0z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E"),
                linear-gradient(180deg, #3e111b 0%, var(--sidebar) 45%, #2b0b12 100%);
            background-position: left bottom, center;
            background-repeat: no-repeat, no-repeat;
            border-right: 1px solid rgba(201, 169, 98, 0.35);
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: var(--champagne) !important;
            font-family: var(--font-serif) !important;
            font-size: 1.4rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.02em;
        }

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span {
            color: #f6ede0 !important;
        }

        [data-testid="stSidebar"] [data-baseweb="input"],
        [data-testid="stSidebar"] [data-baseweb="base-input"] {
            background: var(--sidebar-field) !important;
            border: 1px solid rgba(201, 169, 98, 0.32) !important;
            border-radius: 6px !important;
        }

        [data-testid="stSidebar"] .stTextInput input {
            background: var(--sidebar-field) !important;
            border: 0 !important;
            color: #fff8ee !important;
        }

        [data-testid="stSidebar"] .stTextInput button {
            background: transparent !important;
            color: var(--champagne) !important;
        }

        [data-testid="stSidebar"] .stTextInput button svg {
            fill: var(--champagne) !important;
        }

        [data-testid="stSidebar"] [data-baseweb="input"]:focus-within {
            border-color: var(--gold-soft) !important;
            box-shadow: 0 0 0 2px rgba(201, 169, 98, 0.22) !important;
        }

        [data-testid="stSidebar"] hr {
            border: 0;
            background: linear-gradient(90deg, transparent, rgba(201, 169, 98, 0.45), transparent);
            height: 1px;
        }

        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
            color: rgba(246, 237, 224, 0.78) !important;
        }

        .side-panel {
            background: var(--panel);
            border: 1px solid var(--line);
            border-top: 2px solid var(--gold-soft);
            border-radius: 6px;
            box-shadow: 0 8px 24px rgba(64, 24, 30, 0.045);
            padding: 1.1rem 1.15rem;
            margin-bottom: 1rem;
        }

        .side-panel h3 {
            color: var(--burgundy-deep);
            font-family: var(--font-serif);
            font-size: 1.38rem;
            font-weight: 700;
            border-bottom: 1px solid rgba(201, 169, 98, 0.35);
            margin: 0 0 0.8rem;
            padding-bottom: 0.38rem;
        }

        .side-panel p {
            color: var(--muted);
            font-size: 0.86rem;
            font-weight: 600;
            line-height: 1.45;
            margin: 0 0 0.55rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
        }

        .lens-grid {
            display: grid;
            gap: 0.65rem;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            margin-bottom: 0.85rem;
        }

        .lens-item {
            background: #faf4e8;
            border: 1px solid var(--line);
            border-radius: 6px;
            padding: 0.62rem 0.7rem;
        }

        .lens-item span {
            color: var(--gold);
            display: block;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
        }

        .lens-item strong {
            color: var(--burgundy-deep);
            display: block;
            font-family: var(--font-serif);
            font-size: 1.12rem;
            font-weight: 700;
            line-height: 1.2;
            margin-top: 0.16rem;
        }

        .chip-list {
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
        }

        .soft-chip {
            background: rgba(199, 139, 42, 0.1);
            border: 1px solid rgba(164, 126, 44, 0.34);
            border-radius: 999px;
            color: #6b4914;
            font-size: 0.76rem;
            font-weight: 600;
            padding: 0.22rem 0.62rem;
        }

        .flow-row {
            border-top: 1px solid rgba(228, 212, 183, 0.8);
            padding: 0.68rem 0;
        }

        .flow-row:first-of-type {
            border-top: 0;
            padding-top: 0;
        }

        .flow-row strong {
            color: var(--burgundy);
            display: block;
            font-size: 0.92rem;
            margin-bottom: 0.16rem;
        }

        .flow-row span {
            color: var(--muted);
            display: block;
            font-size: 0.84rem;
            line-height: 1.38;
        }

        .key-row {
            align-items: center;
            border-bottom: 1px solid rgba(201, 169, 98, 0.2);
            display: flex;
            justify-content: space-between;
            padding: 0.48rem 0;
        }

        .key-row span:first-child {
            color: rgba(248, 240, 225, 0.85) !important;
            font-size: 0.9rem;
        }

        .badge {
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            padding: 0.16rem 0.62rem;
        }

        .badge-ready {
            background: rgba(56, 152, 114, 0.22);
            border: 1px solid rgba(117, 214, 174, 0.4);
            color: #a9e6cb !important;
        }

        .badge-missing {
            background: rgba(196, 85, 85, 0.22);
            border: 1px solid rgba(235, 148, 138, 0.42);
            color: #f8c6c0 !important;
        }

        div[data-testid="stAlert"] {
            background: #fdf6e7 !important;
            border: 1px solid var(--line-strong) !important;
            border-left: 4px solid var(--marigold) !important;
            border-radius: 6px !important;
            color: var(--ink-soft) !important;
        }

        div[data-testid="stMetric"] {
            background: var(--panel);
            border: 1px solid var(--line);
            border-top: 2px solid var(--gold-soft);
            border-radius: 6px;
            padding: 0.85rem 0.95rem;
        }

        div[data-testid="stMetric"] label {
            color: var(--gold);
        }

        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricLabel"] p {
            color: var(--gold) !important;
            font-size: 0.74rem !important;
            font-weight: 700 !important;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }

        div[data-testid="stMetricValue"],
        div[data-testid="stMetricValue"] div {
            color: var(--burgundy-deep) !important;
            font-family: var(--font-serif) !important;
            font-weight: 700 !important;
        }

        div[data-testid="stMetricDelta"] {
            color: var(--muted) !important;
        }

        [data-baseweb="tab-list"] {
            border-bottom: 1px solid var(--line) !important;
            gap: 0.5rem;
        }

        [data-baseweb="tab"] {
            color: var(--muted) !important;
            font-weight: 600 !important;
        }

        [data-baseweb="tab"][aria-selected="true"] {
            color: var(--burgundy) !important;
        }

        [data-baseweb="tab-highlight"] {
            background-color: var(--gold) !important;
        }

        .result-shell {
            background: var(--panel);
            border: 1px solid var(--line-strong);
            border-top: 3px solid var(--burgundy);
            border-radius: 6px;
            box-shadow: var(--shadow);
            padding: 1.35rem 1.5rem;
            margin-top: 0.75rem;
        }

        .result-shell h1,
        .result-shell h2,
        .result-shell h3,
        .result-shell h4 {
            color: var(--burgundy-deep);
            font-family: var(--font-serif);
        }

        .result-shell hr {
            border: 0;
            background: linear-gradient(90deg, transparent, var(--gold-soft), transparent);
            height: 1px;
            margin: 1.1rem 0;
        }

        .result-title-row {
            align-items: center;
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            justify-content: space-between;
            margin: 0.3rem 0 0.75rem;
        }

        .result-title-row h3 {
            color: var(--burgundy-deep);
            font-family: var(--font-serif);
            font-size: 1.55rem;
            font-weight: 700;
            margin: 0;
        }

        .result-title-row span {
            color: var(--muted);
            font-size: 0.84rem;
            font-weight: 600;
        }

        .empty-result {
            background: var(--panel);
            background-image: linear-gradient(180deg, #fffdf9 0%, #faf3e6 100%);
            border: 1px dashed var(--gold-soft);
            border-radius: 6px;
            box-shadow: 0 8px 24px rgba(64, 24, 30, 0.04);
            color: var(--muted);
            padding: 1.7rem;
            text-align: center;
        }

        .empty-result strong {
            color: var(--burgundy-deep);
            display: block;
            font-family: var(--font-serif);
            font-size: 1.35rem;
            margin-bottom: 0.35rem;
        }

        .stButton > button,
        .stDownloadButton > button,
        div[data-testid="stFormSubmitButton"] button {
            background: var(--panel);
            border: 1px solid var(--line-strong);
            border-radius: 6px;
            color: var(--burgundy);
            font-family: var(--font-sans);
            font-weight: 700;
            letter-spacing: 0.03em;
            min-height: 2.75rem;
            transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease;
        }

        .stButton > button:hover,
        .stDownloadButton > button:hover {
            background: #faf2e2;
            border-color: var(--gold);
            color: var(--burgundy-deep);
        }

        div[data-testid="stFormSubmitButton"] button {
            background: linear-gradient(180deg, #772130 0%, var(--burgundy) 100%) !important;
            border: 1px solid var(--gold-soft) !important;
            color: #ffffff !important;
            box-shadow: 0 6px 16px rgba(78, 19, 29, 0.22);
        }

        [data-testid="stForm"] div[data-testid="stFormSubmitButton"] button p,
        [data-testid="stForm"] div[data-testid="stFormSubmitButton"] button span,
        div[data-testid="stFormSubmitButton"] button p,
        div[data-testid="stFormSubmitButton"] button span {
            color: #ffffff !important;
            font-weight: 700 !important;
        }

        div[data-testid="stFormSubmitButton"] button:hover {
            background: linear-gradient(180deg, #5d1824 0%, var(--burgundy-deep) 100%) !important;
            border-color: var(--champagne) !important;
        }

        div[data-testid="stFormSubmitButton"] button:disabled {
            background: #dfd3be !important;
            border-color: #cfc0a4 !important;
            box-shadow: none !important;
            color: #7c6862 !important;
        }

        [data-testid="stForm"] div[data-testid="stFormSubmitButton"] button:disabled p,
        [data-testid="stForm"] div[data-testid="stFormSubmitButton"] button:disabled span {
            color: #7c6862 !important;
        }

        [data-testid="stSidebar"] .stButton > button {
            background: rgba(232, 214, 174, 0.08);
            border: 1px solid rgba(201, 169, 98, 0.4);
            color: var(--champagne);
        }

        [data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(232, 214, 174, 0.16);
            border-color: var(--champagne);
            color: #fffaf2;
        }

        @media (max-width: 768px) {
            .block-container {
                padding-top: 0.85rem;
            }

            .app-header {
                grid-template-columns: 1fr;
                padding: 1.2rem;
            }

            .app-header h1.app-title,
            .app-title {
                font-size: 2.35rem !important;
            }

            .header-chips {
                justify-content: flex-start;
                max-width: none;
            }

            .summary-grid,
            .lens-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_default_form_values() -> dict[str, Any]:
    return {
        "couple_name": "Amira and Noah",
        "wedding_location": "Chicago, Illinois",
        "wedding_date": date.today() + timedelta(days=240),
        "guest_count": 120,
        "currency": "USD",
        "budget_range": (35000, 65000),
        "ceremony_type": "Ceremony and reception",
        "wedding_styles": ["Modern", "Romantic", "Cultural fusion"],
        "planning_priorities": ["Venue shortlist", "Vendor research", "Budget allocation", "Timeline"],
        "tone": "Elegant and practical",
        "must_haves": (
            "Indoor-outdoor venue, strong vegetarian menu, live acoustic music, "
            "smooth guest transportation, and a photography-forward schedule."
        ),
        "constraints": (
            "Avoid venues more than 45 minutes from downtown. Keep the design elevated "
            "without relying on heavy floral spend."
        ),
        "traditions": (
            "Blend a short western ceremony with a family tea ceremony. Include space "
            "for speeches from both families."
        ),
    }


def load_sample_values() -> None:
    for key, value in get_default_form_values().items():
        st.session_state[key] = value


def initialize_state() -> None:
    st.session_state.setdefault("plans", [])
    for key, value in get_default_form_values().items():
        st.session_state.setdefault(key, value)


def read_streamlit_secret(name: str) -> str | None:
    try:
        value = st.secrets.get(name)
    except Exception:
        return None
    return str(value) if value else None


def hydrate_env_from_secrets() -> None:
    for key in REQUIRED_KEYS:
        if os.getenv(key):
            continue
        secret_value = read_streamlit_secret(key)
        if secret_value:
            os.environ[key] = secret_value


def apply_key_overrides(google_key: str, tavily_key: str) -> None:
    if google_key.strip():
        os.environ["GOOGLE_API_KEY"] = google_key.strip()
    if tavily_key.strip():
        os.environ["TAVILY_API_KEY"] = tavily_key.strip()


def key_is_ready(name: str) -> bool:
    return bool(os.getenv(name))


def format_budget_range(budget_range: tuple[int, int], currency: str) -> str:
    low, high = budget_range
    return f"{currency} {low // 1000}k - {high // 1000}k"


def format_budget_per_guest(budget_range: tuple[int, int], guest_count: int) -> str:
    if guest_count <= 0:
        return "Not set"
    low, high = budget_range
    average_budget = (low + high) / 2
    return f"{average_budget / guest_count:,.0f} per guest"


def format_days_until(target_date: date) -> str:
    days = (target_date - date.today()).days
    if days == 0:
        return "Today"
    if days == 1:
        return "Tomorrow"
    if days < 0:
        return f"{abs(days)} days ago"
    return f"{days} days out"


def format_list_preview(items: list[str], fallback: str = "Flexible") -> str:
    if not items:
        return fallback
    preview = items[:2]
    suffix = f" +{len(items) - len(preview)}" if len(items) > len(preview) else ""
    return f"{', '.join(preview)}{suffix}"


def render_key_badge(label: str, ready: bool) -> None:
    status_class = "badge-ready" if ready else "badge-missing"
    status_text = "Ready" if ready else "Missing"
    st.markdown(
        f"""
        <div class="key-row">
            <span>{label}</span>
            <span class="badge {status_class}">{status_text}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        """
        <div class="app-header">
            <div>
                <div class="app-kicker">LangChain portfolio project</div>
                <h1 class="app-title">Multi-Agent Wedding Planner</h1>
                <p class="app-subtitle">
                    Your dream wedding, effortlessly orchestrated — from first mood board to last dance.
                </p>
            </div>
            <div class="header-chips">
                <span class="header-chip">3-agent flow</span>
                <span class="header-chip">Live vendor research</span>
                <span class="header-chip">Markdown export</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard_summary(runtime_ready: bool) -> None:
    payload = get_form_payload()
    status_value = "Ready" if runtime_ready else "Keys needed"
    status_note = "Planner can run live" if runtime_ready else "Add Google and Tavily keys"
    guest_note = f"{payload['guest_count']:,} guests"

    st.markdown(
        f"""
        <div class="summary-grid">
            <div class="summary-card">
                <span class="label">Runtime</span>
                <span class="value">{status_value}</span>
                <span class="note">{status_note}</span>
            </div>
            <div class="summary-card">
                <span class="label">Event Date</span>
                <span class="value">{format_days_until(payload["wedding_date"])}</span>
                <span class="note">{payload["wedding_date"].strftime("%b %d, %Y")}</span>
            </div>
            <div class="summary-card">
                <span class="label">Budget</span>
                <span class="value">{format_budget_range(payload["budget_range"], payload["currency"])}</span>
                <span class="note">{format_budget_per_guest(payload["budget_range"], payload["guest_count"])}</span>
            </div>
            <div class="summary-card">
                <span class="label">Planning Focus</span>
                <span class="value">{escape(format_list_preview(payload["planning_priorities"], "Balanced"))}</span>
                <span class="note">{guest_note}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> bool:
    hydrate_env_from_secrets()

    with st.sidebar:
        st.markdown("### Runtime")
        google_override = st.text_input("Google API key", type="password", key="google_key_override")
        tavily_override = st.text_input("Tavily API key", type="password", key="tavily_key_override")
        apply_key_overrides(google_override, tavily_override)

        google_ready = key_is_ready("GOOGLE_API_KEY")
        tavily_ready = key_is_ready("TAVILY_API_KEY")
        render_key_badge("Google (Gemini)", google_ready)
        render_key_badge("Tavily", tavily_ready)

        st.divider()
        st.markdown("### Demo Controls")
        st.button("Load sample brief", width="stretch", on_click=load_sample_values)

        if st.button("Refresh agent clients", width="stretch"):
            load_agent_dependencies.clear()
            st.toast("Agent clients refreshed.")

        st.divider()
        st.markdown("### Saved Runs")
        if st.session_state.plans:
            for plan in st.session_state.plans[:4]:
                st.caption(f"{plan['title']} | {plan['created_at']}")
        else:
            st.caption("No runs yet.")

    return google_ready and tavily_ready


@st.cache_resource(show_spinner=False)
def load_agent_dependencies():
    from agents import delegate_to_subagent1, delegate_to_subagent2
    from models import gemini_model

    return gemini_model, [delegate_to_subagent1, delegate_to_subagent2]


def build_requirements(payload: dict[str, Any]) -> str:
    budget_low, budget_high = payload["budget_range"]
    styles = ", ".join(payload["wedding_styles"]) or "Flexible"
    priorities = ", ".join(payload["planning_priorities"]) or "Balanced planning support"

    return textwrap.dedent(
        f"""
        Couple or event name: {payload["couple_name"]}
        Wedding location: {payload["wedding_location"]}
        Target date: {payload["wedding_date"].strftime("%B %d, %Y")}
        Guest count: {payload["guest_count"]}
        Budget range: {payload["currency"]} {budget_low:,} to {budget_high:,}
        Event scope: {payload["ceremony_type"]}
        Preferred style: {styles}
        Planning priorities: {priorities}
        Planner tone: {payload["tone"]}

        Must-haves:
        {payload["must_haves"].strip() or "None specified."}

        Constraints and sensitivities:
        {payload["constraints"].strip() or "None specified."}

        Cultural, family, or ceremonial details:
        {payload["traditions"].strip() or "None specified."}

        Requested final plan:
        - Executive summary with the planning concept.
        - Venue and vendor research recommendations with clear rationale.
        - Budget allocation by category.
        - Timeline from now through wedding day.
        - Risks, tradeoffs, and open questions for the couple.
        """
    ).strip()


def get_form_payload() -> dict[str, Any]:
    keys = [
        "couple_name",
        "wedding_location",
        "wedding_date",
        "guest_count",
        "currency",
        "budget_range",
        "ceremony_type",
        "wedding_styles",
        "planning_priorities",
        "tone",
        "must_haves",
        "constraints",
        "traditions",
    ]
    return {key: st.session_state[key] for key in keys}


def render_brief_form(runtime_ready: bool) -> bool:
    st.markdown('<div class="section-label">Wedding Brief</div>', unsafe_allow_html=True)

    with st.form("wedding_brief_form"):
        st.markdown('<div class="field-group-title">Basics</div>', unsafe_allow_html=True)
        st.text_input("Couple or project name", key="couple_name")

        col_a, col_b = st.columns(2)
        with col_a:
            st.text_input("Location", key="wedding_location")
            st.number_input("Guest count", min_value=10, max_value=1000, step=10, key="guest_count")
        with col_b:
            st.date_input("Target date", min_value=date.today(), key="wedding_date")
            st.selectbox(
                "Event scope",
                [
                    "Ceremony and reception",
                    "Reception only",
                    "Destination wedding",
                    "Multi-day wedding",
                    "Elopement plus celebration",
                ],
                key="ceremony_type",
            )

        st.markdown('<div class="field-group-title">Budget and Direction</div>', unsafe_allow_html=True)
        budget_col, tone_col = st.columns([1.1, 1])
        with budget_col:
            st.selectbox("Currency", ["USD", "INR", "EUR", "GBP", "CAD", "AUD"], key="currency")
            st.slider(
                "Budget range",
                min_value=5000,
                max_value=250000,
                step=5000,
                key="budget_range",
            )
        with tone_col:
            st.selectbox(
                "Planner tone",
                ["Elegant and practical", "Luxury editorial", "Budget-conscious", "Warm and family-centered"],
                key="tone",
            )
            st.multiselect("Style direction", STYLE_OPTIONS, key="wedding_styles")

        st.markdown('<div class="field-group-title">Priorities and Guardrails</div>', unsafe_allow_html=True)
        st.multiselect("Planning priorities", PRIORITY_OPTIONS, key="planning_priorities")

        notes_a, notes_b = st.columns(2)
        with notes_a:
            st.text_area("Must-haves", height=124, key="must_haves")
            st.text_area("Traditions and family details", height=104, key="traditions")
        with notes_b:
            st.text_area("Constraints", height=244, key="constraints")

        return st.form_submit_button(
            "Generate wedding plan",
            type="primary",
            width="stretch",
            disabled=not runtime_ready,
        )


def invoke_planner(requirements: str) -> tuple[str, float]:
    started = time.perf_counter()
    gemini_model, delegation_tools = load_agent_dependencies()
    system_prompt = WEDDING_PLANNER_AGENT_PROMPT.format(requirements=requirements)
    main_agent = create_agent(
        model=gemini_model,
        tools=delegation_tools,
        name="MainWeddingPlannerAgent",
        system_prompt=system_prompt,
    )
    response = main_agent.invoke({"messages": [HumanMessage(content=USER_PROMPT_FOR_MAIN_AGENT)]})
    content = response["messages"][-1].text
    return content, time.perf_counter() - started


def create_download_name(title: str) -> str:
    slug = "".join(char.lower() if char.isalnum() else "-" for char in title)
    slug = "-".join(part for part in slug.split("-") if part)
    return f"{slug[:44] or 'wedding-plan'}.md"


def save_plan(title: str, requirements: str, content: str, duration: float) -> None:
    st.session_state.plans.insert(
        0,
        {
            "title": title,
            "requirements": requirements,
            "content": content,
            "duration": duration,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        },
    )


def render_project_snapshot() -> None:
    st.markdown(
        f"""
        <div class="side-panel">
            <h3>Agent Flow</h3>
            <div class="flow-row">
                <strong>MainWeddingPlannerAgent</strong>
                <span>Builds the final strategy from the structured wedding brief.</span>
            </div>
            <div class="flow-row">
                <strong>SubAgent1 and SubAgent2</strong>
                <span>Split research tasks for venues, vendors, logistics, and market context.</span>
            </div>
            <div class="flow-row">
                <strong>Tavily Search Tool</strong>
                <span>Retrieves current planning data before synthesis.</span>
            </div>
            <div class="flow-row">
                <strong>{MODEL_NAME}</strong>
                <span>Coordinates reasoning and client-ready recommendations.</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_planning_lens() -> None:
    payload = get_form_payload()
    style_chips = "".join(
        f'<span class="soft-chip">{escape(style)}</span>' for style in payload["wedding_styles"]
    ) or '<span class="soft-chip">Flexible style</span>'
    priority_chips = "".join(
        f'<span class="soft-chip">{escape(priority)}</span>' for priority in payload["planning_priorities"]
    ) or '<span class="soft-chip">Balanced plan</span>'

    st.markdown(
        f"""
        <div class="side-panel">
            <h3>Planning Lens</h3>
            <div class="lens-grid">
                <div class="lens-item">
                    <span>Couple</span>
                    <strong>{escape(payload["couple_name"] or "Untitled")}</strong>
                </div>
                <div class="lens-item">
                    <span>Location</span>
                    <strong>{escape(payload["wedding_location"] or "Not set")}</strong>
                </div>
                <div class="lens-item">
                    <span>Scope</span>
                    <strong>{escape(payload["ceremony_type"])}</strong>
                </div>
                <div class="lens-item">
                    <span>Pace</span>
                    <strong>{format_days_until(payload["wedding_date"])}</strong>
                </div>
            </div>
            <p>Style direction</p>
            <div class="chip-list">{style_chips}</div>
            <p style="margin-top:0.8rem;">Planning priorities</p>
            <div class="chip-list">{priority_chips}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_results() -> None:
    if not st.session_state.plans:
        st.markdown(
            """
            <div class="empty-result">
                <strong>No plan generated yet</strong>
                Complete the brief and run the planner to create a client-ready wedding plan.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    latest = st.session_state.plans[0]

    st.markdown(
        f"""
        <div class="result-title-row">
            <h3>{escape(latest["title"])}</h3>
            <span>Created {escape(latest["created_at"])}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metric_a, metric_b, metric_c = st.columns(3)
    metric_a.metric("Runtime", f"{latest['duration']:.1f}s")
    metric_b.metric("Brief Words", f"{len(latest['requirements'].split()):,}")
    metric_c.metric("Saved Runs", str(len(st.session_state.plans)))

    plan_tab, requirements_tab, architecture_tab = st.tabs(["Plan", "Input Brief", "Architecture"])

    with plan_tab:
        st.markdown('<div class="result-shell">', unsafe_allow_html=True)
        st.markdown(latest["content"])
        st.markdown("</div>", unsafe_allow_html=True)
        st.download_button(
            "Download plan",
            data=latest["content"],
            file_name=create_download_name(latest["title"]),
            mime="text/markdown",
            width="stretch",
        )

    with requirements_tab:
        st.code(latest["requirements"], language="markdown")

    with architecture_tab:
        st.markdown(
            """
            ```text
            Streamlit UI
                -> structured wedding requirements
                -> WEDDING_PLANNER_AGENT_PROMPT
                -> MainWeddingPlannerAgent
                    -> delegate_to_subagent1(query)
                        -> SubAgent1 -> Tavily search_web
                    -> delegate_to_subagent2(query)
                        -> SubAgent2 -> Tavily search_web
                -> synthesized wedding plan
            ```
            """
        )


def handle_submission() -> None:
    payload = get_form_payload()
    requirements = build_requirements(payload)
    title = payload["couple_name"].strip() or "Wedding plan"

    with st.status("Running planner agents", expanded=True) as status:
        st.write("Preparing the main planner prompt.")
        st.write("Loading agent dependencies.")
        try:
            st.write("Delegating research and synthesizing the plan.")
            content, duration = invoke_planner(requirements)
        except Exception as exc:
            status.update(label="Planner run failed", state="error")
            st.error("The planner could not complete the run. Check API keys, quotas, and Tavily access.")
            with st.expander("Technical details"):
                st.code(str(exc))
            return

        save_plan(title=title, requirements=requirements, content=content, duration=duration)
        status.update(label="Plan ready", state="complete")


def main() -> None:
    inject_css()
    initialize_state()
    render_header()

    runtime_ready = render_sidebar()

    if not runtime_ready:
        st.warning("Add Google and Tavily API keys in `.env`, Streamlit secrets, or the sidebar to run the live agents.")

    render_dashboard_summary(runtime_ready=runtime_ready)

    left_col, right_col = st.columns([1.35, 0.8], gap="large")

    with left_col:
        submitted = render_brief_form(runtime_ready=runtime_ready)

    with right_col:
        render_planning_lens()
        render_project_snapshot()

    if submitted:
        handle_submission()

    st.markdown('<div class="section-label">Latest Output</div>', unsafe_allow_html=True)
    render_results()


if __name__ == "__main__":
    main()