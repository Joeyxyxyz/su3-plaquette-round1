OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $5, $6;
fin[0] = measure $5;
fin[1] = measure $6;
