-- first time
cd /Users/vmac/prog/PY/semiotic_harm/RawCollection/eulenspiegel
uv init

-- 
uv add requests beautifulsoup4
uv add tqdm
--

-- running it
uv run python scraper.py --start_year 2025 --end_year 2026

-- dont forget GIT! https://github.com/sovdevs/eulenspiegel-dataset

git add .
git commit -m "Update dataset / add annotations"
git push

