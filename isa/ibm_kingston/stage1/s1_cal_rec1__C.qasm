OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $57;
barrier $68, $67, $57;
fin[0] = measure $68;
fin[1] = measure $67;
rec[0] = measure $57;
