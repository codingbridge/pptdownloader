<?php
session_start();

// 检查 session
if(isset($_SESSION['user_email'])){
    $_SESSION['LAST_ACTIVITY'] = time();
    echo "OK";
} else {
    echo "Session expired";
}
?>
