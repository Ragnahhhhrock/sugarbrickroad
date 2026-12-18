# Promo videos

- `social-copy.md`: YouTube titles/descriptions and social posts.
- `editor/capture.js`: auto-plays the game headlessly (Playwright, fake clock) and saves 30fps frames. Needs a copy of the site where `window.__sbr` also exposes `nextLevel,isBad,xAt,shareCard,showOver,gameOver,setRush,goHome,confetti,cheer`.
- `editor/promo.py portrait|wide [preview]`: beat-synced edit (music/sugar-rush-1 or -2, 152 BPM) with fast cuts, zoom punches, flashes, whip/RGB-split transitions, text pops and confetti. Needs Fredoka.ttf in fonts/ and logo/splash PNGs in assets/.

The rendered MP4s (~30 MB each) are too big for Cloudflare Pages (25 MB file limit), so they live in the project files, not here.
