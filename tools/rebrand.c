/* rebrand PROGRAM DONOR: gives PROGRAM every icon, the version text and nothing else from DONOR, whose own are Dodge's.
   Mozilla's compiled program carries Firefox's name and icons inside; those may not be passed on. */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct { LPWSTR type, name; WORD lang; } Item;
static Item items[4000];
static int count;

static LPWSTR keep(LPCWSTR s) { return IS_INTRESOURCE(s) ? (LPWSTR)s : _wcsdup(s); }
static BOOL CALLBACK lang(HMODULE m, LPCWSTR t, LPCWSTR n, WORD l, LONG_PTR p) {
  (void)m; (void)p;
  if (count == 4000) return FALSE;
  items[count].type = keep(t); items[count].name = keep(n); items[count++].lang = l;
  return TRUE;
}
static BOOL CALLBACK name(HMODULE m, LPCWSTR t, LPWSTR n, LONG_PTR p) { return EnumResourceLanguagesW(m, t, n, lang, p); }
static void list(HMODULE m, LPCWSTR t) { EnumResourceNamesW(m, t, name, 0); }
static void *bytes(HMODULE m, const Item *i, DWORD *size) {
  HRSRC r = FindResourceExW(m, i->type, i->name, i->lang);
  if (!r) return NULL;
  *size = SizeofResource(m, r);
  return LockResource(LoadResource(m, r));
}
static int fail(const char *what) { fprintf(stderr, "%s: error %lu\n", what, GetLastError()); return 1; }

int wmain(int argc, wchar_t **argv) {
  if (argc != 3) return fail("usage: rebrand PROGRAM DONOR");
  const DWORD how = LOAD_LIBRARY_AS_DATAFILE | LOAD_LIBRARY_AS_IMAGE_RESOURCE;
  HMODULE target = LoadLibraryExW(argv[1], NULL, how);
  if (!target) return fail("program");
  list(target, RT_GROUP_ICON); int groups = count;
  list(target, RT_ICON); int icons = count;
  list(target, RT_VERSION); int all = count;
  FreeLibrary(target);
  HMODULE donor = LoadLibraryExW(argv[2], NULL, how);
  if (!donor) return fail("donor");
  Item *old = malloc(sizeof(Item) * all);
  memcpy(old, items, sizeof(Item) * all);
  count = 0;
  list(donor, RT_ICON); int mine = count;
  list(donor, RT_GROUP_ICON); if (count != mine + 1) return fail("donor needs exactly one icon");
  list(donor, RT_VERSION); if (count != mine + 2) return fail("donor needs exactly one version");
  HANDLE u = BeginUpdateResourceW(argv[1], FALSE);
  if (!u) return fail("open for writing");
  DWORD size;
  for (int i = groups; i < all; i++) if (!UpdateResourceW(u, old[i].type, old[i].name, old[i].lang, NULL, 0)) return fail("remove");
  for (int i = 0; i < mine; i++) { void *b = bytes(donor, &items[i], &size); if (!b || !UpdateResourceW(u, RT_ICON, items[i].name, 1033, b, size)) return fail("icon"); }
  void *group = bytes(donor, &items[mine], &size);
  for (int i = 0; i < groups; i++) if (!group || !UpdateResourceW(u, RT_GROUP_ICON, old[i].name, old[i].lang, group, size)) return fail("icon group");
  void *version = bytes(donor, &items[mine + 1], &size);
  if (!version || !UpdateResourceW(u, RT_VERSION, MAKEINTRESOURCEW(1), 1033, version, size)) return fail("version");
  if (!EndUpdateResourceW(u, FALSE)) return fail("save");
  printf("%d icon groups and %d icons replaced\n", groups, icons - groups);
  return 0;
}
