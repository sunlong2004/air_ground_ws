cmake_minimum_required(VERSION 3.8)
project(ag_interfaces)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/UavState.msg"
  "msg/UgvState.msg"
  "msg/RelativePoseRaw.msg"
  "msg/RelativeState.msg"
  "msg/UavControlSetpoint.msg"
  "msg/UgvTrajectory.msg"
  "msg/RendezvousReference.msg"
  "msg/MissionState.msg"
  "msg/NetworkStatus.msg"
  DEPENDENCIES std_msgs geometry_msgs
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
