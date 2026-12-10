#include <windows.h>
#include <string>
#include <vector>
#include <fstream>
#include <cstdlib>

using namespace std;

class FixedStringArray {
private:
    vector<string> data;
    int size;
    int len;

public:
    FixedStringArray(int s, int l) {
        size = s;
        len = l;
        data.resize(size);
    }

    string get(int index) {
        if (index < 0 || index >= size) return "ОШИБКА: индекс вне массива";
        return data[index];
    }

    bool input(const vector<string>& lines) {
        if ((int)lines.size() != size) return false;
        for (int i = 0; i < size; i++) {
            if ((int)lines[i].length() != len) return false;
            data[i] = lines[i];
        }
        return true;
    }

    bool loadFromFile(string filename) {
        ifstream file(filename);
        if (!file.is_open()) return false;
        for (int i = 0; i < size; i++) {
            if (!(file >> data[i])) return false;
            if ((int)data[i].length() != len) return false;
        }
        file.close();
        return true;
    }

    string printAllToString() {
        string s = "Массив (длина = " + to_string(len) + "):\r\n";
        for (int i = 0; i < size; i++)
            s += "  [" + to_string(i) + "] \"" + data[i] + "\"\r\n";
        return s;
    }

    FixedStringArray concat(FixedStringArray& other) {
        FixedStringArray res(size, len * 2);
        for (int i = 0; i < size; i++) res.data[i] = data[i] + other.data[i];
        return res;
    }

    vector<string> mergeUnique(FixedStringArray& other) {
        vector<string> res;
        for (int i = 0; i < size; i++) {
            bool found = false;
            for (int j = 0; j < (int)res.size(); j++)
                if (res[j] == data[i]) found = true;
            if (!found) res.push_back(data[i]);
        }
        for (int i = 0; i < other.size; i++) {
            bool found = false;
            for (int j = 0; j < (int)res.size(); j++)
                if (res[j] == other.data[i]) found = true;
            if (!found) res.push_back(other.data[i]);
        }
        return res;
    }

    int getSize() { return size; }
    int getLen() { return len; }
};

HWND hSizeEdit, hLenEdit, hInputEdit, hSecondEdit, hIndexEdit, hResultEdit;
FixedStringArray* arr = nullptr;

#define ID_CREATE   101
#define ID_INPUT    102
#define ID_LOAD     103
#define ID_GET      104
#define ID_PRINTALL 105
#define ID_CONCAT   106
#define ID_MERGE    107

LRESULT CALLBACK WndProc(HWND, UINT, WPARAM, LPARAM);
void InitControls(HWND hWnd);

string GetText(HWND h) {
    int len = GetWindowTextLengthA(h);
    if (len == 0) return "";
    vector<char> buf(len + 1);
    GetWindowTextA(h, &buf[0], len + 1);
    return string(buf.begin(), buf.begin() + len);
}

vector<string> SplitLines(string text) {
    vector<string> lines;
    string cur = "";
    for (int i = 0; i < (int)text.length(); i++) {
        if (text[i] == '\n') {
            if (!cur.empty() && cur.back() == '\r') cur.pop_back();
            lines.push_back(cur);
            cur = "";
        }
        else cur += text[i];
    }
    if (!cur.empty()) {
        if (cur.back() == '\r') cur.pop_back();
        lines.push_back(cur);
    }
    return lines;
}

void HandleCommand(HWND hWnd, int id) {
    if (id == ID_CREATE) {
        int s = atoi(GetText(hSizeEdit).c_str());
        int l = atoi(GetText(hLenEdit).c_str());
        if (s <= 0 || l <= 0) { SetWindowTextA(hResultEdit, "Ошибка: размер и длина должны быть > 0"); return; }
        if (arr) delete arr;
        arr = new FixedStringArray(s, l);
        SetWindowTextA(hResultEdit, "Массив создан");
    }
    else if (id == ID_INPUT) {
        if (!arr) { SetWindowTextA(hResultEdit, "Сначала создайте массив"); return; }
        if (arr->input(SplitLines(GetText(hInputEdit))))
            SetWindowTextA(hResultEdit, "Массив введён");
        else
            SetWindowTextA(hResultEdit, "Ошибка: неверная длина строки или их количество");
    }
    else if (id == ID_LOAD) {
        if (!arr) { SetWindowTextA(hResultEdit, "Сначала создайте массив"); return; }
        if (arr->loadFromFile("input.txt"))
            SetWindowTextA(hResultEdit, "Загружено из input.txt");
        else
            SetWindowTextA(hResultEdit, "Ошибка загрузки из input.txt");
    }
    else if (id == ID_GET) {
        if (!arr) { SetWindowTextA(hResultEdit, "Сначала создайте массив"); return; }
        int idx = atoi(GetText(hIndexEdit).c_str());
        SetWindowTextA(hResultEdit, arr->get(idx).c_str());
    }
    else if (id == ID_PRINTALL) {
        if (!arr) { SetWindowTextA(hResultEdit, "Сначала создайте массив"); return; }
        SetWindowTextA(hResultEdit, arr->printAllToString().c_str());
    }
    else if (id == ID_CONCAT) {
        if (!arr) { SetWindowTextA(hResultEdit, "Сначала создайте массив"); return; }
        FixedStringArray second(arr->getSize(), arr->getLen());
        second.input(SplitLines(GetText(hSecondEdit)));
        FixedStringArray res = arr->concat(second);
        SetWindowTextA(hResultEdit, res.printAllToString().c_str());
    }
    else if (id == ID_MERGE) {
        if (!arr) { SetWindowTextA(hResultEdit, "Сначала создайте массив"); return; }
        FixedStringArray second(arr->getSize(), arr->getLen());
        second.input(SplitLines(GetText(hSecondEdit)));
        vector<string> res = arr->mergeUnique(second);
        string out = "Результат слияния:\r\n";
        for (int i = 0; i < (int)res.size(); i++)
            out += "  [" + to_string(i) + "] \"" + res[i] + "\"\r\n";
        SetWindowTextA(hResultEdit, out.c_str());
    }
}

LRESULT CALLBACK WndProc(HWND hWnd, UINT message, WPARAM wParam, LPARAM lParam) {
    switch (message) {
    case WM_CREATE:
        InitControls(hWnd);
        break;
    case WM_COMMAND:
        HandleCommand(hWnd, LOWORD(wParam));
        break;
    case WM_DESTROY:
        if (arr) delete arr;
        PostQuitMessage(0);
        break;
    default:
        return DefWindowProc(hWnd, message, wParam, lParam);
    }
    return 0;
}

int WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nCmdShow) {
    const char* CLASS_NAME = "Lab9Class";
    WNDCLASSA wc = {};
    wc.lpfnWndProc = WndProc;
    wc.hInstance = hInstance;
    wc.lpszClassName = CLASS_NAME;
    wc.hbrBackground = (HBRUSH)(COLOR_WINDOW + 1);
    wc.hCursor = LoadCursor(NULL, IDC_ARROW);
    RegisterClassA(&wc);

    HWND hWnd = CreateWindowA(CLASS_NAME, "Лабораторная 9 — Вариант 9",
        WS_OVERLAPPEDWINDOW, CW_USEDEFAULT, CW_USEDEFAULT, 700, 720,
        NULL, NULL, hInstance, NULL);

    ShowWindow(hWnd, nCmdShow);
    UpdateWindow(hWnd);

    MSG msg;
    while (GetMessage(&msg, NULL, 0, 0)) { TranslateMessage(&msg); DispatchMessage(&msg); }
    return (int)msg.wParam;
}

void InitControls(HWND hWnd) {
    CreateWindowA("STATIC", "Количество строк:", WS_CHILD | WS_VISIBLE, 20, 15, 130, 20, hWnd, NULL, NULL, NULL);
    hSizeEdit = CreateWindowA("EDIT", "", WS_CHILD | WS_VISIBLE | WS_BORDER, 155, 12, 50, 22, hWnd, NULL, NULL, NULL);

    CreateWindowA("STATIC", "Длина строки:", WS_CHILD | WS_VISIBLE, 220, 15, 90, 20, hWnd, NULL, NULL, NULL);
    hLenEdit = CreateWindowA("EDIT", "", WS_CHILD | WS_VISIBLE | WS_BORDER, 315, 12, 50, 22, hWnd, NULL, NULL, NULL);

    CreateWindowA("BUTTON", "Создать массив", WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON, 380, 10, 140, 28, hWnd, (HMENU)ID_CREATE, NULL, NULL);

    CreateWindowA("STATIC", "Строки (по одной в строке):", WS_CHILD | WS_VISIBLE, 20, 50, 300, 20, hWnd, NULL, NULL, NULL);
    hInputEdit = CreateWindowA("EDIT", "", WS_CHILD | WS_VISIBLE | WS_BORDER | WS_VSCROLL | ES_MULTILINE | ES_WANTRETURN, 20, 72, 380, 110, hWnd, NULL, NULL, NULL);

    CreateWindowA("BUTTON", "Ввести", WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON, 410, 72, 160, 28, hWnd, (HMENU)ID_INPUT, NULL, NULL);
    CreateWindowA("BUTTON", "Загрузить из файла", WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON, 410, 106, 160, 28, hWnd, (HMENU)ID_LOAD, NULL, NULL);

    CreateWindowA("STATIC", "Индекс:", WS_CHILD | WS_VISIBLE, 20, 195, 50, 20, hWnd, NULL, NULL, NULL);
    hIndexEdit = CreateWindowA("EDIT", "", WS_CHILD | WS_VISIBLE | WS_BORDER, 75, 192, 50, 22, hWnd, NULL, NULL, NULL);
    CreateWindowA("BUTTON", "Вывести элемент", WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON, 135, 190, 140, 28, hWnd, (HMENU)ID_GET, NULL, NULL);
    CreateWindowA("BUTTON", "Вывести весь массив", WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON, 285, 190, 170, 28, hWnd, (HMENU)ID_PRINTALL, NULL, NULL);

    CreateWindowA("STATIC", "Второй массив:", WS_CHILD | WS_VISIBLE, 20, 230, 380, 20, hWnd, NULL, NULL, NULL);
    hSecondEdit = CreateWindowA("EDIT", "", WS_CHILD | WS_VISIBLE | WS_BORDER | WS_VSCROLL | ES_MULTILINE | ES_WANTRETURN, 20, 252, 380, 110, hWnd, NULL, NULL, NULL);

    CreateWindowA("BUTTON", "Сцепление", WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON, 410, 252, 190, 28, hWnd, (HMENU)ID_CONCAT, NULL, NULL);
    CreateWindowA("BUTTON", "Слияние без повторов", WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON, 410, 286, 190, 28, hWnd, (HMENU)ID_MERGE, NULL, NULL);

    CreateWindowA("STATIC", "Результат:", WS_CHILD | WS_VISIBLE, 20, 380, 200, 20, hWnd, NULL, NULL, NULL);
    hResultEdit = CreateWindowA("EDIT", "", WS_CHILD | WS_VISIBLE | WS_BORDER | WS_VSCROLL | ES_MULTILINE | ES_READONLY, 20, 402, 640, 250, hWnd, NULL, NULL, NULL);
}