#include <iostream>
#include <iomanip>

using namespace std;

int main(){
	/*float a, S, V;
	cin >> a;
	S = a * a * 6;
	V = a * a * a;
	cout << "Площадь поверхности куба: " << S;
	cout << "Объем куба: " << V;




	float x, y, ch1, ch2, ch3;
	cin >> x;
	cin >> y;
	ch1 = x + y;
	ch2 = x - y;
	ch3 = x * y;
	if (ch1 > ch2) {
		if (ch1 > ch3) {
			cout << ch1;
		}
		else {
			cout << ch3;
		}
	}
	else {
		if (ch2 > ch3) {
			cout << ch2;
		}
		else {
			cout << ch3;
		}
	}

	float Xs, Xe, dX, x, a, b, c, F;
	int Ac, Bc, Cc, n = 0;
	float data[100][5];
	cin >> Xs;
	cin >> Xe;
	cin >> dX;
	for (x = Xs; x <= Xe; x = x + (int)dX) {
		cin >> a;
		cin >> b;
		cin >> c;
		if (a > 0 || x == 0) {
			if (a > 0 && x == 0) {
				F = x - a / (x - c);
			}
			else {
				F = 1 + x / c;
			}
		}
		else {
			F = a * x * x + b * b * x;
		}
		Ac = static_cast<int>(a);
		Bc = static_cast<int>(b);
		Cc = static_cast<int>(c);
		if ((Ac || Bc) && (Ac || Cc)) {
			F = static_cast<int>(F);
		}
		data[n][0] = x;
		data[n][1] = a;
		data[n][2] = b;
		data[n][3] = c;
		data[n][4] = F;

		n++;
	}
	cout << "x\ta\tb\tc\tF\n";
	for (int i = 0; i < n; i++) {
		cout << data[i][0] << "\t"
			<< data[i][1] << "\t"
			<< data[i][2] << "\t"
			<< data[i][3] << "\t"
			<< data[i][4] << "\n";
	}
}*/


#include <iostream>

using namespace std;

int main() {
	int m, n;
	cin >> m >> n;

	bool found = false;

	for (int x = m; x <= n; x++) {
		bool is_prime = true;

		if (x < 2) {
			is_prime = false;
		}
		else {
			for (int d = 2; d * d <= x; d++) {
				if (x % d == 0) {
					is_prime = false;
					break;
				}
			}
		}

		if (is_prime) {
			cout << x << "\n";
			found = true;
		}
	}

	if (!found) {
		cout << "Absent\n";
	}

	return 0;
}