cmake_minimum_required(VERSION 3.8)
project(os2_demo)
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(example_interfaces REQUIRED)

# The running example (Part 1).
add_executable(counter src/counter.cpp)
add_executable(counter_parallel src/counter_parallel.cpp)
add_executable(counter_one_group src/counter_one_group.cpp)  # Part 4, fix 1
add_executable(counter_mutex src/counter_mutex.cpp)          # Part 5, fix 2
add_executable(counter_local src/counter_local.cpp)          # Part 5, fix 2, faster
add_executable(own_loop src/own_loop.cpp)                    # Part 4, who turns the loop
add_executable(ask_blocking src/ask_blocking.cpp)            # Part 5, the deadlock
# Reference programs for the recaps: read them, run them, copy from them.
add_executable(node_basics src/ref/node_basics.cpp)
add_executable(executors src/ref/executors.cpp)
add_executable(add_server src/ref/add_server.cpp)
add_executable(add_client src/ref/add_client.cpp)

set(TARGETS counter counter_parallel counter_one_group counter_mutex counter_local own_loop ask_blocking
            node_basics executors add_server add_client)
foreach(t ${TARGETS})
  ament_target_dependencies(${t} rclcpp std_msgs example_interfaces)
endforeach()
install(TARGETS ${TARGETS} DESTINATION lib/${PROJECT_NAME})
ament_package()
