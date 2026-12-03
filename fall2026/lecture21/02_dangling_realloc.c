// Sharing pointers is not stable under the growth of regions either
#include <stdio.h>
#include <stdlib.h>

int main(void) {
  size_t cap = 1;
  size_t len = 1;
  int* v = malloc(cap * sizeof(int));
  v[0] = 1;
  void* neighbor = malloc(64);      // this should take up the addresses right *after* our first malloc
  int* first = &v[0];               // borrow an element

  // blah blah assume a bunch of work happens here and now we need to resize v
  v = realloc(v, 1024 * sizeof(int));

  for(int i=1; i < 1024; i++){
    v[i] = i+1;
  }
  
  printf("v[0] = %d, *first = %d  (first=%p, v=%p)\n",
	 v[0], *first, first, v);   // what's wrong here?
  free(v);
  free(neighbor);
  return 0;
}
