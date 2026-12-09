# 元宝搜索 WSA API KEY 配置脚本（PowerShell）
# 用法：右键“使用 PowerShell 运行”，或在 PowerShell 中执行

$ErrorActionPreference = "Stop"

$keyDir = Join-Path $HOME ".yuanbao-search"
$keyFile = Join-Path $keyDir "api_key"

Write-Host "请输入元宝搜索控制台创建的 WSA API KEY。输入过程不回显。"
$secure = Read-Host -Prompt "WSA API KEY" -AsSecureString

$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
    $key = [Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr)
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
}

$key = $key.Trim()

if ([string]::IsNullOrWhiteSpace($key)) {
    throw "密钥为空，未保存。"
}
if ($key -match '[\x00-\x1F\x7F]') {
    throw "密钥包含控制字符，可能是用 Ctrl+V 粘贴造成的。请重试，在提示处用鼠标右键粘贴。"
}
if ($key -match '\s') {
    throw "密钥包含空白字符，请检查是否复制了多余内容。"
}
if ($key.Length -lt 16) {
    throw "密钥长度异常，未保存。请确认复制的是完整的 WSA API KEY。"
}

New-Item -ItemType Directory -Force -Path $keyDir | Out-Null
[System.IO.File]::WriteAllText($keyFile, $key, (New-Object System.Text.UTF8Encoding($false)))
icacls $keyFile /inheritance:r /grant:r "$($env:USERNAME):F" | Out-Null

$key = $null
[GC]::Collect()

Write-Host "已保存到 $keyFile"
Write-Host "验证命令："
Write-Host "python -X utf8 `"$PSScriptRoot\yuanbao_cli.py`" search `"广州天气`" --cnt 10"
