from rest_framework.pagination import PageNumberPagination


class Paginacao(PageNumberPagination):
    page_size = 20                       # 20 por página
    page_size_query_param = 'page_size'  # o cliente pode pedir ?page_size=50
    max_page_size = 100                  # mas nunca mais que 100
