<?php

declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

const ACTIVE_SECONDS = 45;
const COOKIE_NAME = 'gb_presence';

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    http_response_code(405);
    echo '{"error":"method_not_allowed"}';
    exit;
}

/**
 * Keep only active browsers. A separate lock file coordinates requests while
 * the snapshot is replaced as a whole in the same directory.
 */
function updatePresence(string $directory, string $browserId): int
{
    if (!is_dir($directory) && !@mkdir($directory, 0700, true) && !is_dir($directory)) {
        throw new RuntimeException('Cannot create presence directory');
    }

    $lock = @fopen($directory . '/presence.lock', 'c');
    if ($lock === false) {
        throw new RuntimeException('Cannot open presence lock');
    }

    $temp = null;
    try {
        if (!flock($lock, LOCK_EX)) {
            throw new RuntimeException('Cannot lock presence state');
        }

        $file = $directory . '/presence.json';
        $now = time();
        $active = [];
        if (is_file($file)) {
            $saved = @file_get_contents($file);
            if ($saved === false) {
                throw new RuntimeException('Cannot read presence state');
            }
            $records = json_decode($saved, true, 16, JSON_THROW_ON_ERROR);
            if (!is_array($records)) {
                throw new RuntimeException('Invalid presence state');
            }
            foreach ($records as $id => $seenAt) {
                if (is_int($seenAt) && $seenAt > $now - ACTIVE_SECONDS && $seenAt <= $now) {
                    $active[$id] = $seenAt;
                }
            }
        }

        $active[$browserId] = $now;
        $data = json_encode($active, JSON_THROW_ON_ERROR);
        $temp = @tempnam($directory, 'presence-');
        if ($temp === false || realpath(dirname($temp)) !== realpath($directory)
            || @file_put_contents($temp, $data) !== strlen($data) || !@rename($temp, $file)) {
            throw new RuntimeException('Cannot save presence state');
        }
        $temp = null;
        return count($active);
    } finally {
        if (is_string($temp) && is_file($temp)) {
            @unlink($temp);
        }
        flock($lock, LOCK_UN);
        fclose($lock);
    }
}

try {
    $browserId = $_COOKIE[COOKIE_NAME] ?? '';
    if (!is_string($browserId) || !preg_match('/\A[a-f0-9]{32}\z/', $browserId)) {
        $browserId = bin2hex(random_bytes(16));
        $https = $_SERVER['HTTPS'] ?? '';
        setcookie(COOKIE_NAME, $browserId, [
            'path' => '/',
            'secure' => $https !== '' && $https !== 'off',
            'httponly' => true,
            'samesite' => 'Lax',
        ]);
    }
    $count = updatePresence(dirname(__DIR__, 2) . '/var/presence', $browserId);
    echo json_encode(['count' => $count], JSON_THROW_ON_ERROR);
} catch (Throwable $error) {
    error_log('Great Books presence: ' . $error->getMessage());
    http_response_code(503);
    echo '{"error":"presence_unavailable"}';
}
