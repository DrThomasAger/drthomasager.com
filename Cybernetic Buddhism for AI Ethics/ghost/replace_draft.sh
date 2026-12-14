#!/usr/bin/env bash
# (: Sends the article to the Dr Thomas Ager Ghost again, after taking away the earlier draft of the same slug (:
#     bash replace_draft.sh, with Ghost on http://localhost:2368 and Ghost Trial\cookies.txt signed in.
#     Only a post with status draft and this slug is taken away.
# :) End sends the article again :) thank you
set -e
G=http://localhost:2368; J="/c/Users/hanjo/Claude/Projects/Ghost Trial/cookies.txt"; H=(-b "$J" -H "Origin: $G" -H "Accept-Version: v5.0")
cd "$(dirname "$0")"
bb to_ghost_text.clj
for id in $(curl -s "${H[@]}" "$G/ghost/api/admin/posts/?filter=slug:cybernetic-buddhism-for-ai-ethics%2Bstatus:draft&fields=id" | grep -o '"id":"[^"]*"' | cut -d'"' -f4); do
  curl -s -o /dev/null -w "earlier draft taken away %{http_code}\n" "${H[@]}" -X DELETE "$G/ghost/api/admin/posts/$id/"
done
cd "/c/Users/hanjo/Claude/Projects/Ghost Trial"
bb publish.clj "/c/Users/hanjo/Claude/Projects/DrThomasAger/Cybernetic Buddhism for AI Ethics/ghost/cybernetic-buddhism-for-ai-ethics.md"
