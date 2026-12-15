OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $105;
x $106;
barrier $105, $106;
fin[0] = measure $105;
fin[1] = measure $106;
