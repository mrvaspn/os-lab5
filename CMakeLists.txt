cmake_minimum_required(VERSION 3.10)
project(OSLab5 C)

set(CMAKE_C_STANDARD 11)

# Добавляем sqlite3 как часть проекта
add_library(sqlite3 STATIC sqlite3.c)
target_include_directories(sqlite3 PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})

# Основные программы
add_executable(sensor_simulator sensor_simulator.c)
add_executable(logger_db logger_db.c)
target_link_libraries(logger_db sqlite3)