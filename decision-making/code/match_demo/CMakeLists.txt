cmake_minimum_required(VERSION 3.8)
project(match_demo)
set(CMAKE_CXX_STANDARD 17)
find_package(ament_cmake REQUIRED)
find_package(behaviortree_cpp REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)

# The running example: one toy match, run by a behavior tree (Part 1 onwards).
add_executable(toy_match src/toy_match.cpp)
# The trees are read from the source folder, so edits to the XML need no rebuild.
target_compile_definitions(toy_match PRIVATE TREE_DIR="${CMAKE_CURRENT_SOURCE_DIR}/trees")

# Part 2: threads and the blackboard.
add_executable(receiver_demo src/receiver_demo.cpp)   # why each receiver gets its own thread
add_executable(side_status src/side_status.cpp)       # two threads, one blackboard entry

set(TARGETS toy_match receiver_demo side_status)
foreach(t ${TARGETS})
  ament_target_dependencies(${t} behaviortree_cpp)
endforeach()
ament_target_dependencies(receiver_demo rclcpp geometry_msgs)
install(TARGETS ${TARGETS} DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY trees DESTINATION share/${PROJECT_NAME})
ament_package()
