OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $2, $1;
fin[0] = measure $2;
fin[1] = measure $1;
