GRADEFLOW — VERCEL WEB VERSION
=============================

Python Flask web app for Vercel's Python runtime. The interface is generated
by Python; no JavaScript is used. Grade calculations use the included C++
shared library when compatible, with an equivalent Python fallback.

FILES
-----
app.py                  Web interface, validation, result calculations/downloads
marks_engine.cpp        Original C++ console grade engine
marks_engine_vercel.cpp C++ shared-library interface used by the web app
libmarks.so             Linux x86-64 shared library
requirements.txt        Python dependency
vercel.json             Vercel Python runtime routing

DEPLOY
1. Extract this ZIP.
2. Upload ALL files to a GitHub repository.
3. In Vercel choose Add New -> Project and import that repository.
4. Leave Root Directory blank. Use the Other framework preset if needed.
5. Leave Build Command blank/default and deploy.

DATA NOTE
This demonstration version carries the current result register in browser form
data. It does NOT use a permanent cloud database. Download CSV/ZIP regularly.
Do not enter sensitive real student data.

GRADING
A+ 90-100 | A 80-89 | B 70-79 | C 60-69 | D 50-59 | F below 50.
Pass threshold 50%; overall FAIL if any subject is below 50%.

DEVELOPERS
Bushra Sajawal — 26S-SET-2
Sumayya Raja — 26S-SET-66
University of Engineering and Technology, Taxila
