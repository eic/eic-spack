# Included via CMAKE_PROJECT_INCLUDE to replace what upstream gets from conan
# and its clang toolchain file.

# The generated CMake files link to the target name created by conan's
# CMakeDeps; provide it on top of CMake's own FindOpenSSL.
find_package(OpenSSL REQUIRED)
if(NOT TARGET openssl::openssl)
  add_library(openssl::openssl INTERFACE IMPORTED GLOBAL)
  target_link_libraries(openssl::openssl INTERFACE OpenSSL::SSL OpenSSL::Crypto)
endif()

# Upstream links with lld, which does not depend on the order of static
# libraries. Wrap libraries in a group so that GNU ld resolves the circular
# references between the vendored runtime libraries (libcxxrt, libcxx, ...).
if(NOT APPLE)
  foreach(lang C CXX)
    foreach(rule LINK_EXECUTABLE CREATE_SHARED_LIBRARY CREATE_SHARED_MODULE)
      string(REPLACE "<LINK_LIBRARIES>" "-Wl,--start-group <LINK_LIBRARIES> -Wl,--end-group"
        CMAKE_${lang}_${rule} "${CMAKE_${lang}_${rule}}")
    endforeach()
  endforeach()
endif()
