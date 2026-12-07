<?php
// 一時的な確認用（aoharu-intern.worcry.com の301設定の前に、プロキシ経由と直アクセスの違いを見る）。確認後に削除する。
header('Content-Type: text/plain; charset=utf-8');
header('X-Robots-Tag: noindex, nofollow');
header('Cache-Control: no-store');
$h = function_exists('getallheaders') ? getallheaders() : array();
$names = array_keys($h);
sort($names);
$xff = isset($_SERVER['HTTP_X_FORWARDED_FOR']) ? count(explode(',', $_SERVER['HTTP_X_FORWARDED_FOR'])) : 0;
echo "HTTP_HOST=" . (isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : '') . "\n";
echo "SERVER_NAME=" . (isset($_SERVER['SERVER_NAME']) ? $_SERVER['SERVER_NAME'] : '') . "\n";
echo "X_FORWARDED_HOST=" . (isset($_SERVER['HTTP_X_FORWARDED_HOST']) ? $_SERVER['HTTP_X_FORWARDED_HOST'] : '') . "\n";
echo "X_FORWARDED_PROTO=" . (isset($_SERVER['HTTP_X_FORWARDED_PROTO']) ? $_SERVER['HTTP_X_FORWARDED_PROTO'] : '') . "\n";
echo "VIA=" . (isset($_SERVER['HTTP_VIA']) ? $_SERVER['HTTP_VIA'] : '') . "\n";
echo "XFF_HOPS=" . $xff . "\n";
echo "HEADER_NAMES=" . implode(',', $names) . "\n";
