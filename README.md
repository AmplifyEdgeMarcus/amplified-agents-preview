# Amplified Agents website (preview)

Static preview of the Amplified Agents website, served at https://amplifiedagents.ai. www.amplifiedagents.ai redirects to that apex host.

Search engines may index the public pages. `robots.txt` allows crawling and points at `sitemap.xml`. The Snapshot Report confirmation page (`/thank-you`) stays `noindex` and is left out of the XML sitemap. `netlify.toml` publishes this folder with no build step. `CNAME` stays so the current host keeps working until DNS moves.
