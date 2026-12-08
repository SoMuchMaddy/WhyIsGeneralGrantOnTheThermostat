cmake_minimum_required(VERSION 3.20)

project(ShushMute LANGUAGES C CXX)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# OpenCV
find_package(OpenCV REQUIRED)

# MediaPipe must be built separately.
# Set these paths to your MediaPipe installation.
set(MEDIAPIPE_INCLUDE_DIR "" CACHE PATH
    "MediaPipe source/include root")

set(MEDIAPIPE_LIBRARIES "" CACHE STRING
    "MediaPipe libraries and required dependencies")

if(NOT MEDIAPIPE_INCLUDE_DIR OR NOT MEDIAPIPE_LIBRARIES)
    message(FATAL_ERROR
        "Set MEDIAPIPE_INCLUDE_DIR and MEDIAPIPE_LIBRARIES")
endif()

add_executable(ShushMute
    src/main.c
    src/microphone.cpp
    src/gesture.cpp
)

target_include_directories(ShushMute PRIVATE
    src
    ${OpenCV_INCLUDE_DIRS}
    ${MEDIAPIPE_INCLUDE_DIR}
)

target_link_libraries(ShushMute PRIVATE
    ${OpenCV_LIBS}
    ${MEDIAPIPE_LIBRARIES}
    ole32
    uuid
)

if(MSVC)
    target_compile_options(ShushMute PRIVATE
        /W4
        /EHsc
    )
endif()