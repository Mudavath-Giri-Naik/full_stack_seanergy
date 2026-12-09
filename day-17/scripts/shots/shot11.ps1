. "$PSScriptRoot\_common.ps1"; Set-Location "$root\fs-api"
Banner 'pytest (full suite, from fs-api)'
& $py ..\scripts\local_env.py $py -m pytest -q -rs -p no:cacheprovider 2>&1 | Tee-Object -FilePath ..\evidence\pytest_final.txt | Select-Object -Last 4
Set-Location "$root\frontend"
Banner 'npm run build'
npm run build 2>&1 | Tee-Object -FilePath ..\evidence\frontend_build.txt | Select-Object -Last 7
Banner 'npx playwright test tests/day17.spec.ts'
npx playwright test tests/day17.spec.ts --reporter=list 2>&1 | Tee-Object -FilePath ..\evidence\playwright_day17.txt
