#include <windows.h>
#include <string>
#include <vector>
#include <algorithm>
#include <sstream>

// Идентификаторы элементов управления
#define ID_INPUT_EDIT  101
#define ID_BTN_SORT    102
#define ID_RESULT_EDIT 103

// Дескрипторы элементов (чтобы обращаться к ним из процедуры окна)
HWND hInputEdit;
HWND hResultEdit;

// Процедура обработки сообщений окна
LRESULT CALLBACK WindowProc(HWND hwnd, UINT uMsg, WPARAM wParam, LPARAM lParam) {
    switch (uMsg) {
    case WM_CREATE: {
        // Создаем шрифт по умолчанию для красоты
        HFONT hFont = (HFONT)GetStockObject(DEFAULT_GUI_FONT);

        // 1. Метка для ввода
        CreateWindowW(L"STATIC", L"Введите слова (каждое с новой строки):",
            WS_CHILD | WS_VISIBLE, 20, 20, 400, 20, hwnd, NULL, NULL, NULL);

        // 2. Поле ввода (многострочное)
        hInputEdit = CreateWindowW(L"EDIT", L"",
            WS_CHILD | WS_VISIBLE | WS_BORDER | WS_VSCROLL | ES_MULTILINE | ES_AUTOVSCROLL | ES_WANTRETURN,
            20, 45, 400, 150, hwnd, (HMENU)ID_INPUT_EDIT, NULL, NULL);
        SendMessage(hInputEdit, WM_SETFONT, (WPARAM)hFont, TRUE);

        // 3. Кнопка
        CreateWindowW(L"BUTTON", L"Сортировать слова",
            WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON,
            20, 205, 400, 30, hwnd, (HMENU)ID_BTN_SORT, NULL, NULL);

        // 4. Метка для результата
        CreateWindowW(L"STATIC", L"Результат (по алфавиту):",
            WS_CHILD | WS_VISIBLE, 20, 245, 400, 20, hwnd, NULL, NULL, NULL);

        // 5. Поле результата (только для чтения)
        hResultEdit = CreateWindowW(L"EDIT", L"",
            WS_CHILD | WS_VISIBLE | WS_BORDER | WS_VSCROLL | ES_MULTILINE | ES_AUTOVSCROLL | ES_READONLY,
            20, 270, 400, 150, hwnd, (HMENU)ID_RESULT_EDIT, NULL, NULL);
        SendMessage(hResultEdit, WM_SETFONT, (WPARAM)hFont, TRUE);

        return 0;
    }

    case WM_COMMAND: {
        // Если нажата кнопка
        if (LOWORD(wParam) == ID_BTN_SORT) {
            // Получаем текст из поля ввода
            int len = GetWindowTextLengthW(hInputEdit);
            if (len == 0) {
                SetWindowTextW(hResultEdit, L"Слова не введены");
                return 0;
            }

            wchar_t* buffer = new wchar_t[len + 1];
            GetWindowTextW(hInputEdit, buffer, len + 1);
            std::wstring input(buffer);
            delete[] buffer;

            // Разбиваем текст на строки (по символу перевода строки)
            std::wstringstream ss(input);
            std::wstring line;
            std::vector<std::wstring> words;

            while (std::getline(ss, line)) {
                // Убираем символ \r (возврат каретки) в конце строки, если есть
                if (!line.empty() && line.back() == L'\r') {
                    line.pop_back();
                }

                // Убираем пробелы в начале и конце
                size_t first = line.find_first_not_of(L" \t");
                if (first == std::wstring::npos) continue; // Строка пустая
                size_t last = line.find_last_not_of(L" \t");
                words.push_back(line.substr(first, (last - first + 1)));
            }

            // Проверка на пустоту
            if (words.empty()) {
                SetWindowTextW(hResultEdit, L"Слова не введены");
                return 0;
            }

            // Сортируем по алфавиту
            std::sort(words.begin(), words.end());

            // Собираем обратно в строку
            std::wstring result = L"";
            for (size_t i = 0; i < words.size(); ++i) {
                result += words[i];
                if (i != words.size() - 1) {
                    result += L"\r\n"; // Для правильного переноса строк в Windows
                }
            }

            // Выводим результат
            SetWindowTextW(hResultEdit, result.c_str());
        }
        return 0;
    }

    case WM_DESTROY:
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(hwnd, uMsg, wParam, lParam);
}

// Точка входа (main)
int WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nCmdShow) {
    const wchar_t CLASS_NAME[] = L"Lab7_Variant9_Class";

    // Регистрация класса окна
    WNDCLASSW wc = {};
    wc.lpfnWndProc = WindowProc;
    wc.hInstance = hInstance;
    wc.lpszClassName = CLASS_NAME;
    wc.hbrBackground = (HBRUSH)(COLOR_WINDOW + 1);
    wc.hCursor = LoadCursor(NULL, IDC_ARROW);
    RegisterClassW(&wc);

    // Создание главного окна
    HWND hwnd = CreateWindowExW(
        0, CLASS_NAME, L"Лабораторная работа 7 — Вариант 9",
        WS_OVERLAPPEDWINDOW ^ WS_THICKFRAME ^ WS_MAXIMIZEBOX, // Фиксированный размер окна
        CW_USEDEFAULT, CW_USEDEFAULT, 460, 500,
        NULL, NULL, hInstance, NULL
    );

    if (hwnd == NULL) return 0;

    ShowWindow(hwnd, nCmdShow);
    UpdateWindow(hwnd);

    // Цикл сообщений
    MSG msg = {};
    while (GetMessage(&msg, NULL, 0, 0)) {
        TranslateMessage(&msg);
        DispatchMessage(&msg);
    }

    return 0;
}