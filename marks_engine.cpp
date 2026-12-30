#include <iostream>
#include <iomanip>
#include <string>
int main() {
    double obtained, total;
    if (!(std::cin >> obtained >> total) || total <= 0 || obtained < 0 || obtained > total) return 1;
    double pct = obtained / total * 100.0;
    std::string grade = pct >= 90 ? "A+" : pct >= 80 ? "A" : pct >= 70 ? "B" : pct >= 60 ? "C" : pct >= 50 ? "D" : "F";
    std::cout << std::fixed << std::setprecision(2) << pct << "|" << grade << "|" << (pct >= 50 ? "PASS" : "FAIL");
    return 0;
}
