# 0001: TypeScript PWA, Python via Pyodide

Decision (2026-12-19, Jake): build the app as a TypeScript/React/Vite PWA. Learner code runs as real Python via Pyodide in a Web Worker. Content and checkers stay in Python.

Considered: Python web server (Flask/FastAPI: needs paid hosting, no offline); Python mobile frameworks (Flet/Kivy: clunky on phones, store fees); native app (App Store fees, two codebases).
Consequences: one codebase for phone and PC, free hosting, offline. Pyodide is a ~10 MB first download, cached after.
