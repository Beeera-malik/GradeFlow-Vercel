
#include <cstring>
extern "C" int calculate_grade(double obtained, double total, double* pct, char* grade, char* status) {
 if(total<=0 || obtained<0 || obtained>total || !pct || !grade || !status)return 1;
 *pct=obtained/total*100.0;
 const char* g=*pct>=90?"A+":*pct>=80?"A":*pct>=70?"B":*pct>=60?"C":*pct>=50?"D":"F";
 const char* s=*pct>=50?"PASS":"FAIL";
 std::strcpy(grade,g);std::strcpy(status,s);return 0;
}
