import java.util.ArrayList;
import java.util.List;

public class C24 {
    static final class Questao {
        final char resposta;
        final int peso;
        Questao(char resposta, int peso) {
            if (resposta < 'A' || resposta > 'E' || peso < 1) throw new IllegalArgumentException();
            this.resposta = resposta;
            this.peso = peso;
        }
    }
    static final class Correcao {
        final int pontos;
        final int maximo;
        final List<Integer> erros;
        Correcao(int pontos, int maximo, List<Integer> erros) {
            this.pontos = pontos;
            this.maximo = maximo;
            this.erros = List.copyOf(erros);
        }
    }
    static Correcao corrigir(List<Questao> prova, String respostas) {
        if (prova.size() != respostas.length()) throw new IllegalArgumentException("Tamanho");
        int pontos = 0;
        int maximo = 0;
        List<Integer> erros = new ArrayList<>();
        for (int i = 0; i < prova.size(); i++) {
            Questao questao = prova.get(i);
            maximo += questao.peso;
            if (Character.toUpperCase(respostas.charAt(i)) == questao.resposta)
                pontos += questao.peso;
            else erros.add(i + 1);
        }
        return new Correcao(pontos, maximo, erros);
    }
    public static void main(String[] args) {
        List<Questao> prova = List.of(new Questao('A', 2), new Questao('B', 3),
                new Questao('C', 5));
        Correcao resultado = corrigir(prova, "adc");
        System.out.println(resultado.pontos + "/" + resultado.maximo);
        System.out.println(resultado.erros);
    }
}
