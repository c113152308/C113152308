function confirmPurchase(title) {
    return confirm(`確定要購買「${title}」嗎？\n確認後系統將標記為已售出，並解鎖賣家聯絡資訊。`);
}

function confirmDelete(title) {
    return confirm(`確定要將「${title}」從拍賣列表中下架刪除嗎？此動作無法復原。`);
}