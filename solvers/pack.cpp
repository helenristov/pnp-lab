#include <Python.h>
#include <cstdint>
#include <cstring>
// Called through PyDLL with the GIL held. The caller owns the destination.
extern "C" int pack_rows(int n,PyObject* rows,std::uint64_t* out, Py_ssize_t count){
 if(n<1 || n>256 || count<0 || count>100000 || !PyList_CheckExact(rows) || PyList_GET_SIZE(rows)!=count) return 1;
 std::memset(out,0,8*count*sizeof(*out));
 for(Py_ssize_t i=0;i<count;i++){
    auto row=PyList_GET_ITEM(rows,i);
    if(!PyList_CheckExact(row) && !PyTuple_CheckExact(row)) return 2;
    auto len=PySequence_Fast_GET_SIZE(row);
    if(len>3) return 3;
    for(Py_ssize_t j=0;j<len;j++){
        auto obj=PySequence_Fast_GET_ITEM(row,j);
        if(!PyLong_CheckExact(obj)) return 4;
        long x=PyLong_AsLong(obj);
        if(PyErr_Occurred()){PyErr_Clear();return 4;}
        if(!x || x>n || x< -n)return 4;
        int idx=(x<0?-x:x)-1;
        auto p=out+8*i+(idx>>6);
        auto mask=std::uint64_t(1)<<(idx&63);
        if(*p&mask)return 5;
        *p|=mask;
        if(x<0)p[4]|=mask;
    }
 }
 return 0;
}
