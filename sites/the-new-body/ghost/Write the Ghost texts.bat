@echo off
rem Double-click to write the Ghost text of every post again and to open the page that shows them.
rem It runs to_ghost_text.clj and then review_page.clj, both in this folder, with Babashka.
cd /d "%~dp0"
bb to_ghost_text.clj
bb review_page.clj
start "" "%~dp0categories and first posts for review.html"
pause
