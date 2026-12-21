const API_URL = "/notifications";

let chats = [];
let history = [];
let groups = [];

// ==============================
// RECIPIENTS
// ==============================

async function loadChats() {
    const status = document.getElementById("chatStatus");
    const list = document.getElementById("chatList");

    status.textContent = "Загрузка получателей...";

    try {
        const response = await fetch(`${API_URL}/chats`);

        if (!response.ok) {
            throw new Error("Не удалось загрузить получателей");
        }

        chats = await response.json();

        list.innerHTML = "";

        if (chats.length === 0) {
            list.innerHTML = `
                <tr>
                    <td colspan="4" class="empty-message">
                        Получателей пока нет
                    </td>
                </tr>
            `;
        } else {
            chats.forEach(chat => {
                const row = document.createElement("tr");

                const checkboxCell = document.createElement("td");
                const checkbox = document.createElement("input");

                checkbox.type = "checkbox";
                checkbox.className = "chat-checkbox";
                checkbox.value = chat.chat_id;
                checkbox.addEventListener("change", updateSelectedCount);

                checkboxCell.appendChild(checkbox);

                const idCell = document.createElement("td");
                idCell.className = "id-cell";
                idCell.textContent = chat.chat_id;

                const nameCell = document.createElement("td");
                nameCell.textContent = [
                    chat.first_name,
                    chat.last_name
                ].filter(Boolean).join(" ") || "Без имени";

                const usernameCell = document.createElement("td");
                usernameCell.className = "username";
                usernameCell.textContent = chat.username
                    ? `@${chat.username}`
                    : "—";

                row.append(
                    checkboxCell,
                    idCell,
                    nameCell,
                    usernameCell
                );

                list.appendChild(row);
            });
        }

        document.getElementById("chatCount").textContent = chats.length;
        status.textContent = `Получателей загружено: ${chats.length}`;

        updateSelectedCount();

    } catch (error) {
        status.textContent = `Ошибка: ${error.message}`;
    }
}


function toggleAllChats(checked) {
    document.querySelectorAll(".chat-checkbox").forEach(checkbox => {
        checkbox.checked = checked;
    });

    updateSelectedCount();
}


function updateSelectedCount() {
    const selected = document.querySelectorAll(
        ".chat-checkbox:checked"
    ).length;

    document.getElementById("selectedCount").textContent =
        `Выбрано получателей: ${selected}`;

    const checkboxes = document.querySelectorAll(".chat-checkbox");
    const selectAll = document.getElementById("selectAll");

    if (selectAll) {
        selectAll.checked =
            checkboxes.length > 0 &&
            selected === checkboxes.length;

        selectAll.indeterminate =
            selected > 0 && selected < checkboxes.length;
    }
}


// ==============================
// INDIVIDUAL NOTIFICATIONS
// ==============================

async function sendNotifications() {
    const message = document.getElementById("message").value.trim();
    const status = document.getElementById("sendStatus");

    const selectedChats = Array.from(
        document.querySelectorAll(".chat-checkbox:checked")
    ).map(checkbox => checkbox.value);

    if (!message) {
        status.textContent = "Введите текст уведомления";
        return;
    }

    if (selectedChats.length === 0) {
        status.textContent = "Выберите хотя бы одного получателя";
        return;
    }

    status.textContent = "Отправка уведомлений...";

    let successCount = 0;
    let errorCount = 0;

    for (const chatId of selectedChats) {
        try {
            const response = await fetch(`${API_URL}/`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    recipient: chatId,
                    message: message
                })
            });

            if (!response.ok) {
                throw new Error("Ошибка отправки");
            }

            successCount++;

        } catch (error) {
            errorCount++;
        }
    }

    status.textContent =
        `Создано уведомлений: ${successCount}. Ошибок: ${errorCount}.`;

    if (successCount > 0) {
        document.getElementById("message").value = "";
        await loadHistory();
    }
}


// ==============================
// GROUPS
// ==============================

async function loadGroups() {
    const status = document.getElementById("groupsStatus");
    const list = document.getElementById("groupsList");

    status.textContent = "Загрузка групп...";

    try {
        const response = await fetch(`${API_URL}/groups`);

        if (!response.ok) {
            throw new Error("Не удалось загрузить группы");
        }

        groups = await response.json();

        list.innerHTML = "";

        if (groups.length === 0) {
            status.textContent = "Групп пока нет";
            return;
        }

        status.textContent = `Групп загружено: ${groups.length}`;

        groups.forEach(group => {
            list.appendChild(createGroupElement(group));
        });

    } catch (error) {
        status.textContent = `Ошибка: ${error.message}`;
    }
}


function createGroupElement(group) {
    const container = document.createElement("div");
    container.className = "group-card";

    const header = document.createElement("div");
    header.className = "group-card-header";

    const info = document.createElement("div");

    const name = document.createElement("h3");
    name.textContent = group.name;

    const description = document.createElement("p");
    description.textContent = group.description || "Без описания";

    info.append(name, description);

    const memberCount = chats.filter(chat =>
        (chat.group_ids || []).includes(group.id)
    ).length;

    const count = document.createElement("span");
    count.className = "group-member-count";
    count.textContent = `Участников: ${memberCount}`;

    header.append(info, count);

    const actions = document.createElement("div");
    actions.className = "group-actions";

    const manageButton = document.createElement("button");
    manageButton.textContent = "Управление участниками";
    manageButton.addEventListener("click", () => {
        toggleGroupMembers(group.id, membersBlock);
    });

    const sendButton = document.createElement("button");
    sendButton.className = "primary-btn";
    sendButton.textContent = "Отправить группе";
    sendButton.addEventListener("click", () => {
        sendGroupNotification(group.id, group.name);
    });

    const deleteButton = document.createElement("button");
    deleteButton.textContent = "Удалить группу";
    deleteButton.addEventListener("click", () => {
        showDeleteGroupConfirmation(group.id, group.name, container);
    });

    actions.append(manageButton, sendButton, deleteButton);

    const membersBlock = document.createElement("div");
    membersBlock.className = "group-members";
    membersBlock.hidden = true;

    container.append(header, actions, membersBlock);

    return container;
}


// ==============================
// DELETE GROUP
// ==============================

function showDeleteGroupConfirmation(groupId, groupName, container) {
    const existingConfirmation = container.querySelector(
        ".group-delete-confirmation"
    );

    if (existingConfirmation) {
        existingConfirmation.remove();
        return;
    }

    const confirmation = document.createElement("div");
    confirmation.className = "group-delete-confirmation";

    const message = document.createElement("p");
    message.textContent =
        `Удалить группу «${groupName}»? Участники останутся в списке получателей.`;

    const buttons = document.createElement("div");
    buttons.className = "group-send-actions";

    const cancelButton = document.createElement("button");
    cancelButton.textContent = "Отмена";
    cancelButton.addEventListener("click", () => {
        confirmation.remove();
    });

    const confirmButton = document.createElement("button");
    confirmButton.className = "primary-btn";
    confirmButton.textContent = "Удалить";

    const status = document.createElement("p");
    status.className = "status-message";

    confirmButton.addEventListener("click", async () => {
        await deleteGroup(groupId, confirmation, confirmButton, status);
    });

    buttons.append(cancelButton, confirmButton);
    confirmation.append(message, buttons, status);

    container.appendChild(confirmation);
}


async function deleteGroup(groupId, confirmation, button, status) {
    button.disabled = true;
    status.textContent = "Удаление группы...";

    try {
        const response = await fetch(`${API_URL}/groups/${groupId}`, {
            method: "DELETE"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Не удалось удалить группу");
        }

        await loadChats();
        await loadGroups();

    } catch (error) {
        status.textContent = `Ошибка: ${error.message}`;
        button.disabled = false;
    }
}


// ==============================
// CREATE GROUP
// ==============================

async function createGroup() {
    const nameInput = document.getElementById("groupName");
    const descriptionInput = document.getElementById("groupDescription");
    const status = document.getElementById("groupCreateStatus");

    const name = nameInput.value.trim();
    const description = descriptionInput.value.trim();

    if (!name) {
        status.textContent = "Введите название группы";
        return;
    }

    status.textContent = "Создание группы...";

    try {
        const response = await fetch(`${API_URL}/groups`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                name: name,
                description: description
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Не удалось создать группу");
        }

        nameInput.value = "";
        descriptionInput.value = "";

        status.textContent = "Группа успешно создана";

        await loadGroups();

    } catch (error) {
        status.textContent = `Ошибка: ${error.message}`;
    }
}


// ==============================
// GROUP MEMBERS
// ==============================

function toggleGroupMembers(groupId, block) {
    if (!block.hidden) {
        block.hidden = true;
        return;
    }

    renderGroupMembers(groupId, block);
    block.hidden = false;
}


function renderGroupMembers(groupId, block) {
    const groupChats = chats.filter(chat =>
        (chat.group_ids || []).includes(groupId)
    );

    block.innerHTML = "";

    const title = document.createElement("h4");
    title.textContent = "Участники группы";

    block.appendChild(title);

    if (groupChats.length === 0) {
        const empty = document.createElement("p");
        empty.textContent = "В группе пока нет участников";
        block.appendChild(empty);
    } else {
        groupChats.forEach(chat => {
            const row = document.createElement("div");
            row.className = "group-member";

            const name = document.createElement("span");

            name.textContent = [
                chat.first_name,
                chat.last_name
            ].filter(Boolean).join(" ") || chat.chat_id;

            if (chat.username) {
                name.textContent += ` (@${chat.username})`;
            }

            const removeButton = document.createElement("button");
            removeButton.textContent = "Удалить";

            removeButton.addEventListener("click", async () => {
                await removeGroupMember(groupId, chat.chat_id);
            });

            row.append(name, removeButton);
            block.appendChild(row);
        });
    }

    const addBlock = document.createElement("div");
    addBlock.className = "group-add-member";

    const select = document.createElement("select");

    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = "Выберите получателя";

    select.appendChild(placeholder);

    const availableChats = chats.filter(chat =>
        !(chat.group_ids || []).includes(groupId)
    );

    availableChats.forEach(chat => {
        const option = document.createElement("option");
        option.value = chat.chat_id;

        option.textContent = [
            chat.first_name,
            chat.last_name
        ].filter(Boolean).join(" ") || chat.chat_id;

        if (chat.username) {
            option.textContent += ` (@${chat.username})`;
        }

        select.appendChild(option);
    });

    const addButton = document.createElement("button");
    addButton.textContent = "+ Добавить";

    addButton.addEventListener("click", async () => {
        if (!select.value) {
            return;
        }

        await addGroupMember(groupId, select.value);
    });

    addBlock.append(select, addButton);
    block.appendChild(addBlock);
}


// ==============================
// ADD MEMBER
// ==============================

async function addGroupMember(groupId, chatId) {
    try {
        const response = await fetch(
            `${API_URL}/groups/${groupId}/members?chat_id=${encodeURIComponent(chatId)}`,
            {
                method: "POST"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Не удалось добавить участника");
        }

        await refreshGroupData(groupId);

    } catch (error) {
        alert(`Ошибка: ${error.message}`);
    }
}


// ==============================
// REMOVE MEMBER
// ==============================

async function removeGroupMember(groupId, chatId) {
    try {
        const response = await fetch(
            `${API_URL}/groups/${groupId}/members/${encodeURIComponent(chatId)}`,
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Не удалось удалить участника");
        }

        await refreshGroupData(groupId);

    } catch (error) {
        alert(`Ошибка: ${error.message}`);
    }
}


// ==============================
// REFRESH GROUP DATA
// ==============================

async function refreshGroupData(groupId) {
    await loadChats();

    const group = groups.find(item => item.id === groupId);

    if (!group) {
        await loadGroups();
        return;
    }

    const cards = document.querySelectorAll(".group-card");

    cards.forEach(card => {
        const title = card.querySelector(".group-card-header h3");

        if (title && title.textContent === group.name) {
            const membersBlock = card.querySelector(".group-members");

            if (membersBlock) {
                renderGroupMembers(groupId, membersBlock);
                membersBlock.hidden = false;
            }
        }
    });

    await loadGroups();
}


// ==============================
// GROUP NOTIFICATION
// ==============================

async function sendGroupNotification(groupId, groupName) {
    const card = Array.from(
        document.querySelectorAll(".group-card")
    ).find(element =>
        element.querySelector(".group-card-header h3")?.textContent === groupName
    );

    if (!card) return;

    const existingForm = card.querySelector(".group-send-form");

    if (existingForm) {
        existingForm.remove();
        return;
    }

    const form = document.createElement("div");
    form.className = "group-send-form";

    const title = document.createElement("h4");
    title.textContent = `Новое уведомление для группы «${groupName}»`;

    const textarea = document.createElement("textarea");
    textarea.placeholder = "Введите текст уведомления...";

    const buttons = document.createElement("div");
    buttons.className = "group-send-actions";

    const cancelButton = document.createElement("button");
    cancelButton.textContent = "Отмена";
    cancelButton.addEventListener("click", () => form.remove());

    const sendButton = document.createElement("button");
    sendButton.className = "primary-btn";
    sendButton.textContent = "Отправить";

    const status = document.createElement("p");
    status.className = "status-message";

    sendButton.addEventListener("click", async () => {
        const message = textarea.value.trim();

        if (!message) {
            status.textContent = "Введите текст уведомления";
            return;
        }

        sendButton.disabled = true;
        status.textContent = "Отправка уведомлений...";

        try {
            const response = await fetch(
                `${API_URL}/groups/${groupId}/send`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ message })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Ошибка групповой рассылки"
                );
            }

            status.textContent =
                `Уведомления поставлены в очередь. Получателей: ${data.recipients_count}`;

            textarea.disabled = true;
            sendButton.remove();
            cancelButton.textContent = "Закрыть";

            await loadHistory();

        } catch (error) {
            status.textContent = `Ошибка: ${error.message}`;
            sendButton.disabled = false;
        }
    });

    buttons.append(cancelButton, sendButton);

    form.append(title, textarea, buttons, status);
    card.appendChild(form);

    textarea.focus();
}


// ==============================
// HISTORY
// ==============================

async function loadHistory() {
    const status = document.getElementById("historyStatus");
    const list = document.getElementById("historyList");

    status.textContent = "Загрузка истории...";

    try {
        const response = await fetch(`${API_URL}/history`);

        if (!response.ok) {
            throw new Error("Не удалось загрузить историю");
        }

        history = await response.json();

        list.innerHTML = "";

        if (history.length === 0) {
            list.innerHTML = `
                <tr>
                    <td colspan="4" class="empty-message">
                        История пока пуста
                    </td>
                </tr>
            `;
        } else {
            history.forEach(item => {
                const row = document.createElement("tr");

                const idCell = document.createElement("td");
                idCell.className = "id-cell";
                idCell.textContent = item.id;

                const nameCell = document.createElement("td");
                nameCell.textContent = item.name;

                const messageCell = document.createElement("td");
                messageCell.textContent = item.message;

                const statusCell = document.createElement("td");

                const badge = document.createElement("span");
                badge.className = `status-badge status-${item.status}`;
                badge.textContent = getStatusName(item.status);

                statusCell.appendChild(badge);

                row.append(
                    idCell,
                    nameCell,
                    messageCell,
                    statusCell
                );

                list.appendChild(row);
            });
        }

        document.getElementById("notificationCount").textContent =
            history.length;

        status.textContent = `Записей загружено: ${history.length}`;

    } catch (error) {
        status.textContent = `Ошибка: ${error.message}`;
    }
}


function getStatusName(status) {
    const statuses = {
        pending: "Ожидает",
        processing: "Отправляется",
        sent: "Отправлено",
        failed: "Ошибка"
    };

    return statuses[status] || status;
}


// ==============================
// INITIALIZATION
// ==============================

document.addEventListener("DOMContentLoaded", () => {
    loadChats();
    loadHistory();
    loadGroups();
});