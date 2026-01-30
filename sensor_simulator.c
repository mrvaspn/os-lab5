#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#ifdef _WIN32
    #include <windows.h>
    #define sleep_sec(s) Sleep((s)*1000)
#else
    #include <unistd.h>
    #define sleep_sec(s) sleep(s)
#endif

int main() {
    FILE* f;
    srand(time(NULL));
    printf("Имитатор датчика запущен\n");
    while (1) {
        double temp = 18.0 + (rand() / (double)RAND_MAX) * 10.0;
        f = fopen("sensor_data.txt", "w");
        if (f) {
            fprintf(f, "%.1f\n", temp);
            fclose(f);
        }
        sleep_sec(5);
    }
    return 0;
}