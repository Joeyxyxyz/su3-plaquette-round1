OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $137;
x $147;
barrier $137, $147;
fin[0] = measure $137;
fin[1] = measure $147;
