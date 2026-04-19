from rest_framework import serializers


class EmptySerializer(serializers.Serializer):
    pass


class MessageSerializer(serializers.Serializer):
    message = serializers.CharField()
