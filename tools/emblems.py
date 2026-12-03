# -*- coding: utf-8 -*-
"""原创生肖线描徽记。全部路径由本项目手绘编写，不使用第三方图库。"""

EMBLEMS = {
"rat": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M87 80C64 78 48 96 50 122c2 26 22 42 48 42 27 0 46-17 47-41 1-24-15-42-38-43"/>
  <path d="M79 81c-9-18 5-30 18-16"/>
  <path d="M83 77c-4-9 2-15 9-8"/>
  <path d="M54 118c-8-3-14 4-10 11 3 6 11 6 14 0"/>
  <circle cx="104" cy="109" r="2.8" fill="currentColor" stroke="none"/>
  <path d="M57 108l-18-5M57 116l-20 2M59 124l-17 7"/>
  <path d="M144 144c22 6 28 22 15 30-10 6-23 1-22-9 1-7 9-9 12-4"/>
  <path d="M85 160v8M116 162v7"/>
  <circle cx="180" cy="66" r="2" fill="currentColor" stroke="none"/>
  <path d="M195 86h8M199 82v8" opacity=".65"/>
</g>
""",
"ox": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M74 96c-18 2-31-7-38-22-4-9 4-15 11-9 10 9 18 13 31 10"/>
  <path d="M166 96c18 2 31-7 38-22 4-9-4-15-11-9-10 9-18 13-31 10"/>
  <path d="M78 86c0-16 18-27 42-27s42 11 42 27v38c0 22-18 38-42 38s-42-16-42-38z"/>
  <path d="M96 101c7-5 15-5 22 0M122 101c7-5 15-5 22 0"/>
  <ellipse cx="120" cy="130" rx="24" ry="17"/>
  <circle cx="111" cy="128" r="2.5" fill="currentColor" stroke="none"/>
  <circle cx="129" cy="128" r="2.5" fill="currentColor" stroke="none"/>
  <path d="M108 143c8 4 16 4 24 0"/>
  <path d="M76 100c-9-3-15 3-15 10 0 8 8 12 15 8M164 100c9-3 15 3 15 10 0 8-8 12-15 8"/>
  <circle cx="184" cy="52" r="2" fill="currentColor" stroke="none"/>
</g>
""",
"tiger": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M78 88c-10-13-10-27 2-32 9-3 18 4 22 14M162 88c10-13 10-27-2-32-9-3-18 4-22 14"/>
  <path d="M76 96c0-20 19-33 44-33s44 13 44 33v24c0 26-19 46-44 46s-44-20-44-46z"/>
  <path d="M96 86c8-4 16-4 24 0M120 86c8-4 16-4 24 0"/>
  <circle cx="103" cy="99" r="2.8" fill="currentColor" stroke="none"/>
  <circle cx="137" cy="99" r="2.8" fill="currentColor" stroke="none"/>
  <path d="M120 112l-7 9 7 6 7-6z"/>
  <path d="M105 137c10 7 20 7 30 0"/>
  <path d="M96 64l-6 13M144 64l6 13M86 104l-14-3M154 104l14-3M88 122l-14 3M152 122l14 3"/>
  <path d="M62 150h8M70 146v8" opacity=".6"/>
</g>
""",
"rabbit": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M96 84C86 46 94 28 108 32c12 4 12 26 8 50M144 84c10-38 2-56-12-52-12 4-12 26-8 50"/>
  <path d="M78 102c0-22 18-36 42-36s42 14 42 36v20c0 25-18 44-42 44s-42-19-42-44z"/>
  <circle cx="103" cy="103" r="2.7" fill="currentColor" stroke="none"/>
  <circle cx="137" cy="103" r="2.7" fill="currentColor" stroke="none"/>
  <path d="M120 116l-5 8h10z"/>
  <path d="M120 124v7M120 131c-5 6-12 7-17 3M120 131c5 6 12 7 17 3"/>
  <path d="M88 154c-9 4-9 14 1 14 8 0 12-7 8-12"/>
  <path d="M78 128l-14 2M162 128l14 2" opacity=".62"/>
</g>
""",
"dragon": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M168 118c-17 10-34 7-50 14-15 6-19 20-34 22-14 2-24-7-33 1-11 10-3 25 10 26 11 1 17-8 12-16-4-6-12-5-15 0"/>
  <path d="M169 118c-8-3-13-11-11-20 3-11 14-16 23-12 8 3 12 10 11 17-1 8-9 13-17 11l-7-2"/>
  <path d="M192 96c8 0 14 5 14 12 0 6-5 11-12 12l-13 3"/>
  <path d="M190 75c-10-8-12-21-4-30 4 9 10 12 17 10-5 8-4 14 1 19"/>
  <path d="M186 46l-5-10M193 48l5-11M200 54l11-8"/>
  <circle cx="185" cy="99" r="2.4" fill="currentColor" stroke="none"/>
  <path d="M205 112c10 2 17 9 21 19M202 118c4 10 3 18-2 24M198 112l12-4"/>
  <path d="M148 128l-5-11M137 133l-8-8M125 140l-7-6M111 150l-6-7"/>
  <path d="M164 132c-4 13-11 20-22 25M145 157l-3 18M136 176l7 4M136 176l-6 8"/>
  <path d="M114 151c-1 12-8 18-18 21M96 172l-3 17M88 190l7 4M88 190l-7 8"/>
  <path d="M74 176c8-12 18-19 30-23M96 161c3-5 8-5 11 0M111 151c3-5 8-5 11 0M88 171c3-5 8-5 11 0" opacity=".72"/>
  <path d="M128 111c-2-10 4-17 13-19M118 106c-5-7-4-15 1-21" opacity=".7"/>
  <path d="M60 72l6-6M64 68l-6 5" opacity=".7"/>
  <circle cx="215" cy="160" r="5" opacity=".65"/>
</g>
""",

"snake": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M72 188c-21-8-19-30 1-35 24-6 34 12 55 8 20-4 19-27 41-31 18-3 31 10 27 25-4 14-21 17-28 7-5-8 1-17 9-16"/>
  <path d="M177 162c10-3 18 3 17 12-1 8-10 13-17 9-6-3-6-11-1-14"/>
  <path d="M194 174l13 5M194 174l12 9M188 161l5-9M197 163l10-6"/>
  <circle cx="184" cy="166" r="2.4" fill="currentColor" stroke="none"/>
  <path d="M86 169c4-7 11-8 16-3M111 176c4-7 11-8 16-3M136 169c4-7 11-8 16-3M156 153c4-7 11-8 16-3" opacity=".65"/>
  <path d="M63 49l6 6M67 45l-6 6" opacity=".7"/>
</g>
""",
"horse": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M156 84c6-17 22-22 33-12 9 9 5 25-7 29-7 2-13-1-15-6-2-5 2-9 7-8"/>
  <path d="M181 63l-3-12M191 66l7-10M184 90c3 1 5 3 5 6"/>
  <path d="M151 87c-14 2-21 13-16 26 6 15 12 24 5 37-8 16-27 20-46 16"/>
  <path d="M145 74c-17 5-22 23-19 41M137 69c-19 12-20 31-15 50"/>
  <path d="M94 166c18 2 35-2 46-14 8-9 7-22 15-31 6-8 18-11 27-8"/>
  <path d="M96 168l-4 26M112 170l2 24M129 162l7 22M153 143l16 26"/>
  <path d="M94 166c-18 5-25 18-20 30M74 196c-8 6-9 16-3 22"/>
  <path d="M102 156c11 7 24 6 34-1" opacity=".65"/>
  <circle cx="170" cy="81" r="2.4" fill="currentColor" stroke="none"/>
  <path d="M55 59h9M59 55v9" opacity=".65"/>
</g>
""",

"goat": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M92 80C74 64 76 43 91 44c13 1 13 19 0 23M148 80c18-16 16-37 1-36-13 1-13 19 0 23"/>
  <path d="M86 94c0-14 15-24 34-24s34 10 34 24v22c0 20-15 33-34 33s-34-13-34-33z"/>
  <path d="M83 91c-13-3-19 5-17 14 2 7 10 9 17 6M157 91c13-3 19 5 17 14-2 7-10 9-17 6"/>
  <circle cx="106" cy="103" r="2.5" fill="currentColor" stroke="none"/>
  <circle cx="134" cy="103" r="2.5" fill="currentColor" stroke="none"/>
  <path d="M112 115c5 3 11 3 16 0M120 118v8"/>
  <path d="M110 149c3 12 7 18 10 20 3-2 7-8 10-20"/>
  <path d="M66 61l7 5M70 57l-7 5" opacity=".6"/>
</g>
""",
"monkey": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <circle cx="120" cy="108" r="38"/>
  <circle cx="78" cy="106" r="14"/><circle cx="162" cy="106" r="14"/>
  <path d="M94 96c6-10 16-14 26-9 10-5 20-1 26 9 5 9 1 21-8 27-4 3-9 5-18 5s-14-2-18-5c-9-6-13-18-8-27z"/>
  <circle cx="109" cy="101" r="2.6" fill="currentColor" stroke="none"/>
  <circle cx="131" cy="101" r="2.6" fill="currentColor" stroke="none"/>
  <path d="M115 116c3 2 7 2 10 0M120 109v7M113 124c5 5 9 5 14 0"/>
  <path d="M82 178c2-27 15-43 38-43s36 16 38 43"/>
  <path d="M158 180c24 4 31-14 20-27-7-8-19-5-20 4"/>
  <path d="M96 48c7-9 17-12 24-6M143 50c3-6 9-7 13-3" opacity=".65"/>
</g>
""",
"rooster": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M110 68c-5-13 2-22 11-24-1 10 4 16 12 17-5-12 0-22 10-25 1 12 6 17 12 17"/>
  <path d="M112 88c-8 8-11 18-10 29-13 10-19 27-14 43 7 22 31 31 50 20 18-10 22-32 12-49-6-10-7-22-14-31-6-8-16-13-24-12z"/>
  <path d="M140 98l18 6-18 7z"/>
  <path d="M139 111c-2 9 0 14 5 16 4-3 6-8 6-15"/>
  <circle cx="133" cy="94" r="2.5" fill="currentColor" stroke="none"/>
  <path d="M89 151c-25-12-40-2-45 15 15-3 26 2 34 12-9-23 8-21 19-14"/>
  <path d="M89 151c-4-17 3-25 13-31" opacity=".7"/>
  <path d="M108 180v12M111 192l-8 4M111 192l8 4M131 180v12M134 192l-8 4M134 192l8 4"/>
  <path d="M58 59l8 3M62 55l-8 3" opacity=".65"/>
</g>
""",
"dog": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M84 92c-7-20 4-34 18-32 9 1 13 8 13 15"/>
  <path d="M90 72c-16-4-24 11-17 25 5 10 17 10 23 2"/>
  <path d="M78 108c0-20 18-33 40-33 19 0 34 11 39 28l16 10c5 4 4 11-3 13l-19 5c-8 13-21 21-36 21-21 0-37-13-37-32z"/>
  <circle cx="104" cy="101" r="2.6" fill="currentColor" stroke="none"/>
  <path d="M159 113c-5 4-9 9-10 15 4-1 7 1 8 5 3-3 7-4 11-3"/>
  <path d="M120 139c5 2 10 0 13-4M120 139c-2 6 0 11 5 13"/>
  <path d="M90 168c4 10 13 16 25 16M126 163c9 4 20 3 28-2"/>
  <circle cx="136" cy="166" r="3" fill="none"/>
  <path d="M181 55h8M185 51v8" opacity=".6"/>
</g>
""",
"pig": """
<g fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M84 92c-11-14-8-29 6-32 8-2 15 3 19 12M156 92c11-14 8-29-6-32-8-2-15 3-19 12"/>
  <path d="M84 102c0-20 16-32 36-32s36 12 36 32v22c0 22-16 38-36 38s-36-16-36-38z"/>
  <ellipse cx="120" cy="132" rx="24" ry="16"/>
  <circle cx="112" cy="131" r="2.2" fill="currentColor" stroke="none"/>
  <circle cx="128" cy="131" r="2.2" fill="currentColor" stroke="none"/>
  <path d="M110 143c7 5 13 5 20 0"/>
  <circle cx="102" cy="102" r="2.4" fill="currentColor" stroke="none"/>
  <circle cx="138" cy="102" r="2.4" fill="currentColor" stroke="none"/>
  <path d="M78 166c6 12 20 20 42 20s36-8 42-20"/>
  <path d="M173 173c15 1 21 12 12 20-7 6-17 1-15-7 1-6 8-7 11-3" opacity=".8"/>
  <path d="M55 62l7 4M59 58l-7 4" opacity=".6"/>
</g>
""",
}
