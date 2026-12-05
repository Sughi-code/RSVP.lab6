<?php

declare(strict_types=1);

$public = realpath(dirname(__DIR__) . '/public');
$requestUri = $_SERVER['REQUEST_URI'] ?? '/';
$path = parse_url($requestUri, PHP_URL_PATH);
$path = is_string($path) ? rawurldecode($path) : '';

if ($path === '/api/visitors.php') {
    require $public . '/api/visitors.php';
    return true;
}

if ($path === '/index.html' || $path === '/books/thomas-more-utopian.html') {
    $target = $path === '/index.html' ? '/' : '/books/thomas-more-utopia.html';
    $query = parse_url($requestUri, PHP_URL_QUERY);
    header('Location: ' . $target . (is_string($query) && $query !== '' ? '?' . $query : ''), true, 301);
    return true;
}

if ($path === '/') {
    require $public . '/index.html';
    return true;
}

if ($path !== '/404.html' && !str_contains($path, "\0")) {
    $fullPath = realpath($public . $path);
    $allowed = ['html', 'css', 'js', 'svg', 'jpg', 'png', 'txt', 'xml'];
    if ($fullPath && str_starts_with($fullPath, $public . DIRECTORY_SEPARATOR)
        && is_file($fullPath) && in_array(pathinfo($fullPath, PATHINFO_EXTENSION), $allowed, true)) {
        return false;
    }
}

http_response_code(404);
header('Content-Type: text/html; charset=utf-8');
header('X-Robots-Tag: noindex');
require $public . '/404.html';
return true;
