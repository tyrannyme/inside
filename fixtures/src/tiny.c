// The smallest program worth looking into. It's never run, so it needs no system behind it.
int from_library(int);

#if defined(__APPLE__)
#define PUT(name) __asm__(".section __TEXT,__const\n.globl _" #name "\n_" #name ":\n.incbin \"" #name ".bin\"\n")
#elif defined(_WIN32)
#define PUT(name) __asm__(".section .rdata,\"dr\"\n.globl " #name "\n" #name ":\n.incbin \"" #name ".bin\"\n")
#else
#define PUT(name) __asm__(".section .rodata\n.globl " #name "\n.type " #name ", %object\n.size " #name ", 3000\n" #name ":\n.incbin \"" #name ".bin\"\n.text\n")
#endif

PUT(first);   // 3000 bytes of noise
PUT(second);  // the same 3000 bytes again
PUT(picture); // a PNG picture
extern const unsigned char first[], second[], picture[];

int settings[4] = {1, 2, 3, 4};
int table[3000] = {7};
int scratch[5000];

__attribute__((noinline)) int add_up(int n) {
  int sum = 0;
  for (int i = 0; i < n; i++) sum += table[i % 3000] * settings[i & 3] + first[i % 3000] + second[(i * 7) % 3000] + picture[0];
  return sum;
}

#ifdef NEWER
__attribute__((noinline)) int brand_new(int n) { return from_library(n * 3) ^ n; }
#endif

int start(void) {
  scratch[3] = add_up(40);
#ifdef NEWER
  scratch[4] = brand_new(5) + add_up(41);
#endif
  return from_library(scratch[3]);
}
