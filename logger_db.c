#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "sqlite3.h"

#ifdef _WIN32
    #include <windows.h>
    #define sleep_sec(s) Sleep((s)*1000)
#else
    #include <unistd.h>
    #define sleep_sec(s) sleep(s)
#endif

// Получить текущее время в строку
void get_time_str(char* buf, size_t len) {
    time_t t = time(NULL);
    struct tm tm_info;
#ifdef _WIN32
    localtime_s(&tm_info, &t);
#else
    localtime_r(&t, &tm_info);
#endif
    strftime(buf, len, "%Y-%m-%d %H:%M:%S", &tm_info);
}

int main() {
    sqlite3 *db;
    char *err_msg = 0;
    int rc;

    // Создаём/открываем базу
    rc = sqlite3_open("temperature.db", &db);
    if (rc != SQLITE_OK) {
        fprintf(stderr, " Не удалось открыть БД: %s\n", sqlite3_errmsg(db));
        return 1;
    }

    // Создаём таблицу, если не существует
    const char *sql = "CREATE TABLE IF NOT EXISTS readings ("
                      "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                      "timestamp TEXT NOT NULL, "
                      "temperature REAL NOT NULL);";
    rc = sqlite3_exec(db, sql, 0, 0, &err_msg);
    if (rc != SQLITE_OK) {
        fprintf(stderr, " Ошибка создания таблицы: %s\n", err_msg);
        sqlite3_free(err_msg);
        sqlite3_close(db);
        return 1;
    }

    printf(" Логгер с БД запущен. Жду данные...\n");

    while (1) {
        FILE* f = fopen("sensor_data.txt", "r");
        if (f) {
            double temp;
            if (fscanf(f, "%lf", &temp) == 1) {
                printf(" Прочитана температура: %.1f\n", temp);
                
                char time_str[100];
                get_time_str(time_str, sizeof(time_str));

                char sql_insert[256];
                snprintf(sql_insert, sizeof(sql_insert),
                         "INSERT INTO readings (timestamp, temperature) VALUES ('%s', %.1f);",
                         time_str, temp);

                rc = sqlite3_exec(db, sql_insert, 0, 0, &err_msg);
                if (rc != SQLITE_OK) {
                    fprintf(stderr, "Ошибка INSERT: %s\n", err_msg);
                    sqlite3_free(err_msg);
                } else {
                    printf("Записано в БД: %.1f (время: %s)\n", temp, time_str);
                }
            }
            fclose(f);
        } else {
            printf(" Файл sensor_data.txt не найден. Убедитесь, что имитатор запущен.\n");
        }
        sleep_sec(10);
    }

    sqlite3_close(db);
    return 0;
}