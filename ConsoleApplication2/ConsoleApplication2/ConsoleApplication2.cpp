#include <iostream>
#include <string>
#include <algorithm>
#include <ctime> 
#include <cstdlib> 

using namespace std;

struct SCIENTIST {
    string NAME;    
    int DAY[3];  
    string STUDY;    
};

bool compareByStudy(const SCIENTIST& a, const SCIENTIST& b) {
    return a.STUDY < b.STUDY;
}

int main() {
    setlocale(LC_ALL, "Rus"); 
    srand(time(0));    

    const int N = 8;
    SCIENTIST SPISOK[N];

    string names[] = { "Алексеев Алексей", "Иванов Иван", "Смирнов Олег",
                      "Андреев Андрей", "Кузнецов Петр", "Попов Дмитрий",
                      "Антонов Антон", "Соколов Сергей", "Лебедев Николай", "Козлов Илья" };

    string studies[] = { "Физика", "Химия", "Биология", "Математика",
                        "Астрономия", "Геология", "История", "Информатика" };

    cout << "--- Автоматическое заполнение базы данных (8 ученых) ---" << endl;

    for (int i = 0; i < N; i++) {
        SPISOK[i].NAME = names[rand() % 10];

        SPISOK[i].STUDY = studies[rand() % 8];

        SPISOK[i].DAY[0] = rand() % 28 + 1; 
        SPISOK[i].DAY[1] = rand() % 12 + 1; 
        SPISOK[i].DAY[2] = rand() % 50 + 1950; 
    }

    sort(SPISOK, SPISOK + N, compareByStudy);

    cout << "\n--- Список ученых (отсортирован по направлению науки) ---" << endl;
    for (int i = 0; i < N; i++) {
        cout << SPISOK[i].NAME
            << " | Наука: " << SPISOK[i].STUDY
            << " | Дата рождения: " << SPISOK[i].DAY[0] << "."
            << SPISOK[i].DAY[1] << "." << SPISOK[i].DAY[2] << endl;
    }

   
    cout << "\n--- Ученые, чья фамилия начинается на 'А' ---" << endl;
    int k = 0; 
    for (int i = 0; i < N; i++) {
        if (!SPISOK[i].NAME.empty() && (SPISOK[i].NAME[0] == 'А' || SPISOK[i].NAME[0] == 'а')) {
            cout << "Фамилия, имя: " << SPISOK[i].NAME
                << " | Наука: " << SPISOK[i].STUDY
                << " | Дата рождения: " << SPISOK[i].DAY[0] << "."
                << SPISOK[i].DAY[1] << "." << SPISOK[i].DAY[2] << endl;
            k++;
        }
    }

    if (k == 0) {
        cout << "Ученых с фамилией на букву 'А' не найдено." << endl;
    }

    return 0;
}