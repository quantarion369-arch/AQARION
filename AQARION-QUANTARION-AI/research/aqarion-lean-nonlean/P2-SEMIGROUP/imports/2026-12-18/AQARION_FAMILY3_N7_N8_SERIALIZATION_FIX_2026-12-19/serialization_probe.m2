x = {{12},{12},{16},{20}};
s = toString x;
print("SERIALIZED=");
print(s);
assert(#s > 2);
h = openOut "serialization_probe.out";
h << "column3Degrees = " << s << ";" << endl;
close h;
