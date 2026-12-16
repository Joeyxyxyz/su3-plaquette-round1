OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $50, $49;
fin[0] = measure $50;
fin[1] = measure $49;
