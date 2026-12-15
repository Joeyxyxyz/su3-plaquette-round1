OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $137;
barrier $137, $147, $148;
fin[0] = measure $137;
fin[1] = measure $147;
rec[0] = measure $148;
