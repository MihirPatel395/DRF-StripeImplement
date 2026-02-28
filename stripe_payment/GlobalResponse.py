from rest_framework.response import Response
from rest_framework import status

def DefualtResponse(msg=None):
    if msg:
        return Response({
            "Error":msg
        },status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    return Response({
        "Error":'INTERNAL_SERVER_ERROR'
    },status.HTTP_500_INTERNAL_SERVER_ERROR)

def CustomeResponse(msg,status):
    return Response({
        "Message":msg
    },status)