#include <stdio.h>

#include <c_api.h>

int main(int argc, char** argv) {
  ModelCalcerHandle* handle = ModelCalcerCreate();
  if (argc < 2 || !LoadFullModelFromFile(handle, argv[1])) {
    printf("%s\n", GetErrorString());
    return 1;
  }
  printf("float features: %zu\n", GetFloatFeaturesCount(handle));
  ModelCalcerDelete(handle);
  return 0;
}
