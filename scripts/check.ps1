$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $domain = (Get-Content static/CNAME -Raw).Trim()
    $baseURL = "https://$domain/"
    if (!(Select-String -Path .github/workflows/deploy.yml -SimpleMatch $baseURL -Quiet)) {
        throw 'Check the deployment URL against static/CNAME.'
    }

    $pages = hugo list all
    if ($LASTEXITCODE) { throw 'Cannot read the Hugo page list.' }
    $posts = @($pages | ConvertFrom-Csv | Where-Object {
        $_.kind -eq 'page' -and $_.section -eq 'posts'
    })
    $drafts = @($posts | Where-Object draft -eq 'true')
    Write-Host "Posts: $($posts.Count), drafts: $($drafts.Count)"
    $duplicates = $posts | Group-Object permalink | Where-Object Count -gt 1
    if ($duplicates) {
        $duplicates.Group | Format-List path, permalink
        throw 'Duplicate post URLs. Set a unique slug.'
    }

    $cache = Join-Path $PWD 'resources/_gen/cache'
    hugo --baseURL $baseURL --cacheDir $cache --minify --renderToMemory --printPathWarnings --panicOnWarning
    if ($LASTEXITCODE) { throw 'Hugo build failed or emitted warnings.' }
}
finally {
    Pop-Location
}
