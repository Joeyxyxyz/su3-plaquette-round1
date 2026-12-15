OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $2;
barrier $2, $1, $0;
fin[0] = measure $2;
fin[1] = measure $1;
rec[0] = measure $0;
